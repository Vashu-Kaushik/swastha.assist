from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.service import generate_assistant_reply, get_ai_status
from app.core.database import get_db
from app.core.rate_limit import rate_limit_ai
from app.core.security import get_current_user, get_optional_user
from app.models.entities import (
    Article,
    Bookmark,
    ChatConversation,
    ChatMessage,
    FoodLog,
    HydrationLog,
    MoodLog,
    Recipe,
    Routine,
    RoutineActivity,
    SleepLog,
    User,
    UserPreference,
    UserProfile,
    WellnessGoal,
)
from app.services.wellness_engine import ROUTINE_TEMPLATES, calculate_duration_minutes

router = APIRouter(tags=["Knowledge Library, Bookmarks & Swastha AI"])


class ChatSendRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str = Field(min_length=1, max_length=2000)
    use_personal_context: bool = False


class ChatFeedbackRequest(BaseModel):
    feedback: str = Field(pattern="^(helpful|not_helpful)$")


class ConfirmActionRequest(BaseModel):
    action_type: str
    payload: dict = Field(default_factory=dict)


@router.get("/articles")
def list_articles(
    category: Optional[str] = None,
    audience: Optional[str] = None,
    search: Optional[str] = None,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    q = db.query(Article).filter(Article.is_published == True)  # noqa: E712
    if category:
        q = q.filter(Article.category == category)
    if audience:
        q = q.filter(Article.audience == audience)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter((Article.title.ilike(term)) | (Article.summary.ilike(term)))
    items = q.order_by(Article.title).all()

    bookmarked_ids = set()
    if current_user:
        bookmarked_ids = {
            b.item_id for b in db.query(Bookmark).filter(
                Bookmark.user_id == current_user.id, Bookmark.item_type == "article"
            ).all()
        }

    return [
        {
            "id": a.id,
            "slug": a.slug,
            "title": a.title,
            "category": a.category,
            "audience": a.audience,
            "summary": a.summary,
            "body_markdown": a.body_markdown,
            "reading_minutes": a.reading_minutes,
            "author_label": a.author_label,
            "review_status": a.review_status,
            "safety_note": a.safety_note,
            "published_at": a.published_at.isoformat() if a.published_at else None,
            "sources": [{"organization": s.organization, "title": s.title, "url": s.url} for s in a.sources],
            "bookmarked": a.id in bookmarked_ids,
        }
        for a in items
    ]


@router.post("/articles/{article_id}/bookmark")
def toggle_article_bookmark(article_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    art = db.query(Article).filter(Article.id == article_id).first()
    if not art:
        raise HTTPException(status_code=404, detail="Article not found.")
    existing = db.query(Bookmark).filter(
        Bookmark.user_id == current_user.id, Bookmark.item_type == "article", Bookmark.item_id == art.id
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"bookmarked": False}
    db.add(Bookmark(user_id=current_user.id, item_type="article", item_id=art.id))
    db.commit()
    return {"bookmarked": True}


# --- Swastha AI Assistant ---

@router.get("/assistant/status")
def assistant_status():
    return get_ai_status()


@router.get("/assistant/conversations")
def list_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convs = db.query(ChatConversation).filter(ChatConversation.user_id == current_user.id).order_by(ChatConversation.updated_at.desc()).all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "use_personal_context": c.use_personal_context,
            "updated_at": c.updated_at.isoformat(),
            "messages": [
                {
                    "id": m.id,
                    "role": m.role,
                    "content": m.content,
                    "provider_used": m.provider_used,
                    "is_safety_escalation": m.is_safety_escalation,
                    "sources": m.sources_json,
                    "proposed_action": m.proposed_action_json,
                    "feedback": m.feedback,
                    "created_at": m.created_at.isoformat(),
                }
                for m in c.messages
            ],
        }
        for c in convs
    ]


@router.post("/assistant/chat", dependencies=[Depends(rate_limit_ai)])
async def send_assistant_message(
    payload: ChatSendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.conversation_id:
        conv = db.query(ChatConversation).filter(
            ChatConversation.id == payload.conversation_id,
            ChatConversation.user_id == current_user.id,
        ).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        title = payload.message.strip()[:56] + ("…" if len(payload.message.strip()) > 56 else "")
        conv = ChatConversation(
            user_id=current_user.id,
            title=title,
            use_personal_context=payload.use_personal_context,
        )
        db.add(conv)
        db.flush()

    user_msg = ChatMessage(conversation_id=conv.id, role="user", content=payload.message.strip())
    db.add(user_msg)
    db.flush()

    # Build minimal permitted context ONLY when user explicitly opted in
    context_summary = ""
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if payload.use_personal_context and (prefs and prefs.ai_context_consent):
        prof = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        today = date.today()
        bits = []
        if prof:
            if prof.profession:
                bits.append(f"Profession: {prof.profession}")
            if prof.dietary_preference:
                bits.append(f"Diet: {prof.dietary_preference}")
            if prof.fitness_experience:
                bits.append(f"Fitness level: {prof.fitness_experience}")
            if prof.wellness_goals_json:
                bits.append(f"Goals: {', '.join(prof.wellness_goals_json[:3])}")
        today_water = sum(
            h.amount_ml
            for h in db.query(HydrationLog).filter(HydrationLog.user_id == current_user.id, HydrationLog.log_date == today).all()
        )
        today_meals = db.query(FoodLog).filter(FoodLog.user_id == current_user.id, FoodLog.log_date == today).all()
        today_kcal = int(sum(m.energy_kcal for m in today_meals))
        latest_sleep = db.query(SleepLog).filter(SleepLog.user_id == current_user.id).order_by(SleepLog.sleep_date.desc()).first()
        latest_mood = db.query(MoodLog).filter(MoodLog.user_id == current_user.id).order_by(MoodLog.logged_at.desc()).first()
        active_routine = db.query(Routine).filter(Routine.user_id == current_user.id, Routine.is_active == True).first()  # noqa: E712
        bits.append(f"Today's hydration: {today_water} ml")
        bits.append(f"Today's food diary: {len(today_meals)} entries ({today_kcal} kcal)")
        if latest_sleep:
            bits.append(f"Latest sleep: {latest_sleep.duration_hours} hrs ({latest_sleep.sleep_date})")
        if latest_mood:
            bits.append(f"Latest mood: {latest_mood.mood_label} ({latest_mood.mood_score}/5)")
        if active_routine:
            bits.append(f"Active routine: {active_routine.name}")
        context_summary = "\n- " + "\n- ".join(bits)

    reply = await generate_assistant_reply(
        db,
        query=payload.message.strip(),
        context_summary=context_summary,
        user_id=current_user.id,
    )
    asst_msg = ChatMessage(
        conversation_id=conv.id,
        role="assistant",
        content=reply["content"],
        provider_used=reply["provider_used"],
        is_safety_escalation=reply["is_safety_escalation"],
        sources_json=reply["sources"],
        proposed_action_json=reply["proposed_action"],
    )
    db.add(asst_msg)
    db.commit()
    db.refresh(asst_msg)

    return {
        "conversation_id": conv.id,
        "message": {
            "id": asst_msg.id,
            "role": "assistant",
            "content": asst_msg.content,
            "provider_used": asst_msg.provider_used,
            "is_safety_escalation": asst_msg.is_safety_escalation,
            "sources": asst_msg.sources_json,
            "proposed_action": asst_msg.proposed_action_json,
            "created_at": asst_msg.created_at.isoformat(),
        },
    }


@router.post("/assistant/messages/{message_id}/feedback")
def submit_message_feedback(
    message_id: str,
    payload: ChatFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msg = db.query(ChatMessage).join(ChatConversation).filter(
        ChatMessage.id == message_id, ChatConversation.user_id == current_user.id
    ).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found.")
    msg.feedback = payload.feedback
    db.commit()
    return {"message": "Feedback recorded."}


@router.post("/assistant/confirm-action")
def confirm_proposed_action(
    payload: ConfirmActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Explicit user confirmation gate before Swastha AI modifies stored data."""
    if payload.action_type == "create_goal":
        title = str(payload.payload.get("title") or "Consistent wellness habit").strip()[:200]
        g = WellnessGoal(
            user_id=current_user.id,
            title=title,
            category=str(payload.payload.get("category") or "routine"),
            horizon=str(payload.payload.get("horizon") or "short_term"),
        )
        db.add(g)
        db.commit()
        return {"message": f"Added goal: {g.title}", "href": "/dashboard/know-yourself"}

    if payload.action_type == "create_routine_template":
        tkey = str(payload.payload.get("template_type") or "office_professional")
        if tkey not in ROUTINE_TEMPLATES:
            tkey = "office_professional"
        tmpl = ROUTINE_TEMPLATES[tkey]
        db.query(Routine).filter(Routine.user_id == current_user.id).update({"is_active": False})
        r = Routine(user_id=current_user.id, name=str(payload.payload.get("name") or tmpl["label"]), template_type=tkey, is_active=True)
        db.add(r)
        db.flush()
        for idx, (title, cat, st, en) in enumerate(tmpl["activities"]):
            db.add(RoutineActivity(
                routine_id=r.id, user_id=current_user.id, title=title, category=cat,
                start_time=st, end_time=en, duration_minutes=calculate_duration_minutes(st, en),
                sort_order=idx,
            ))
        db.commit()
        return {"message": f"Created routine: {r.name}", "href": "/dashboard/routine"}

    if payload.action_type == "log_hydration":
        amount_ml = max(50, min(2000, int(payload.payload.get("amount_ml") or 250)))
        db.add(HydrationLog(user_id=current_user.id, log_date=date.today(), amount_ml=amount_ml))
        db.commit()
        return {"message": f"Logged +{amount_ml} ml water to today's hydration!", "href": "/dashboard"}

    if payload.action_type == "log_recipe_to_diary":
        recipe_id = str(payload.payload.get("recipe_id") or "")
        recipe = db.query(Recipe).filter(
            Recipe.id == recipe_id,
            (Recipe.created_by_user_id.is_(None)) | (Recipe.created_by_user_id == current_user.id),
        ).first()
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found.")
        slot = str(payload.payload.get("meal_slot") or recipe.meal_type)
        if slot not in ("breakfast", "mid_morning", "lunch", "evening_snack", "dinner"):
            slot = "lunch"
        servings = max(0.25, min(10.0, float(payload.payload.get("servings") or 1.0)))
        db.add(
            FoodLog(
                user_id=current_user.id,
                log_date=date.today(),
                meal_slot=slot,
                item_name=recipe.title[:200],
                serving_label=f"{servings:g} × {recipe.portion_description}"[:100],
                servings=servings,
                energy_kcal=round((recipe.energy_kcal_per_serving or 0) * servings, 1),
                protein_g=round((recipe.protein_g_per_serving or 0) * servings, 1),
                carbs_g=round((recipe.carbs_g_per_serving or 0) * servings, 1),
                fat_g=round((recipe.fat_g_per_serving or 0) * servings, 1),
                fiber_g=round(4.0 * servings, 1),
                recipe_id=recipe.id,
            )
        )
        db.commit()
        return {"message": f"Logged '{recipe.title}' to today's Food Diary!", "href": "/dashboard/nutrition"}

    raise HTTPException(status_code=400, detail="Unsupported proposed action.")


@router.delete("/assistant/conversations/{conversation_id}")
def delete_conversation(conversation_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(ChatConversation).filter(
        ChatConversation.id == conversation_id, ChatConversation.user_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"message": "Conversation deleted."}

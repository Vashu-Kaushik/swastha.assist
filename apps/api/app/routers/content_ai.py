from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.service import _call_gemini, generate_assistant_reply, get_ai_status
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_ai
from app.core.security import get_current_user, get_optional_user
from app.models.entities import (
    Allergy,
    Article,
    Bookmark,
    ChatConversation,
    ChatMessage,
    FoodLog,
    HealthProfile,
    HydrationLog,
    MedicalCondition,
    Medication,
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
from app.services.wellness_engine import (
    ROUTINE_TEMPLATES,
    calculate_duration_minutes,
    calculate_safe_bmi_and_energy,
    estimate_food_expenditure,
)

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
        latest_sleep = db.query(SleepLog).filter(SleepLog.user_id == current_user.id).order_by(SleepLog.log_date.desc()).first()
        latest_mood = db.query(MoodLog).filter(MoodLog.user_id == current_user.id).order_by(MoodLog.logged_at.desc()).first()
        active_routine = db.query(Routine).filter(Routine.user_id == current_user.id, Routine.is_active == True).first()  # noqa: E712
        bits.append(f"Today's hydration: {today_water} ml")
        bits.append(f"Today's food diary: {len(today_meals)} entries ({today_kcal} kcal)")
        if latest_sleep:
            bits.append(f"Latest sleep: {latest_sleep.duration_hours} hrs ({latest_sleep.log_date})")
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


# --- Cross-Pillar AI Personalized Recommendations (Gemini + Deterministic Fallback) ---

class DomainRecommendationRequest(BaseModel):
    domain: str = Field(pattern="^(dashboard|routine|nutrition|fitness|mental_wellness|health_card)$")


@router.post("/ai/recommendations", dependencies=[Depends(rate_limit_ai)])
async def generate_domain_recommendations(
    payload: DomainRecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate personalized, non-clinical wellness recommendations across every
    Swastha Assist pillar using the user's real stored profile, Health Card,
    regional Indian state/cuisine, grocery budget, and cuisine dataset taxonomy.
    """
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    allergies = [a.allergen for a in db.query(Allergy).filter(Allergy.user_id == current_user.id).all()]
    conditions = [c.condition_name for c in db.query(MedicalCondition).filter(MedicalCondition.user_id == current_user.id).all()]
    meds = [m.name for m in db.query(Medication).filter(Medication.user_id == current_user.id).all()]
    active_routine = db.query(Routine).filter(Routine.user_id == current_user.id, Routine.is_active == True).first()  # noqa: E712
    latest_sleep = db.query(SleepLog).filter(SleepLog.user_id == current_user.id).order_by(SleepLog.log_date.desc()).first()
    latest_mood = db.query(MoodLog).filter(MoodLog.user_id == current_user.id).order_by(MoodLog.logged_at.desc()).first()
    today_water = sum(
        h.amount_ml for h in db.query(HydrationLog).filter(HydrationLog.user_id == current_user.id, HydrationLog.log_date == date.today()).all()
    )
    today_kcal = int(sum(
        m.energy_kcal for m in db.query(FoodLog).filter(FoodLog.user_id == current_user.id, FoodLog.log_date == date.today()).all()
    ))

    is_minor = bool(profile and profile.is_minor) or bool(profile and profile.age_years and profile.age_years < 18)
    bmi_info = calculate_safe_bmi_and_energy(
        age_years=profile.age_years if profile else None,
        height_cm=hp.height_cm if hp else None,
        weight_kg=hp.weight_kg if hp else None,
        gender=profile.gender if profile else None,
        activity_level=profile.activity_level if profile else None,
    )
    budget = estimate_food_expenditure(
        profile.food_budget if profile else "moderate",
        profile.monthly_food_budget_inr if profile else None,
    )

    state_label = (profile.region if profile and profile.region else "India")
    cuisine_label = (profile.regional_cuisine if profile and profile.regional_cuisine else "Pan-India / Mixed")
    diet_label = (profile.dietary_preference if profile and profile.dietary_preference else "vegetarian")
    cook_time = (profile.cooking_availability if profile and profile.cooking_availability else "30_45_min").replace("_", " ")
    wake = profile.wake_time if profile and profile.wake_time else "06:30"
    bed = profile.bedtime if profile and profile.bedtime else "22:30"
    sleep_hrs = round(calculate_duration_minutes(bed, wake) / 60.0, 1)
    fitness_lvl = profile.fitness_experience if profile and profile.fitness_experience else "beginner"
    act_lvl = profile.activity_level if profile and profile.activity_level else "moderate"
    goals = (profile.wellness_goals_json if profile else []) or ["General holistic wellness"]

    # Deterministic safe fallback tailored to real stored inputs
    fallback_map = {
        "dashboard": (
            f"Daily Focus for {current_user.full_name.split()[0]}",
            f"Shaped around your {diet_label} diet ({cuisine_label}), {sleep_hrs}h sleep window ({bed}–{wake}), {act_lvl} pace, and ₹{budget['monthly_inr']:,}/month food plan.",
            [
                f"Hydration check: {today_water} ml logged today — sip steady glasses across work/study breaks.",
                f"Meals logged today: {today_kcal} kcal. Stick to {cuisine_label} staples fitting your {cook_time} prep time.",
                f"Prioritize your top focus: {goals[0]} with a short {fitness_lvl}-level movement block.",
            ],
        ),
        "routine": (
            f"Routine Coaching ({wake} – {bed})",
            f"Your planned sleep window is {sleep_hrs} hours around a {profile.work_status if profile and profile.work_status else 'balanced'} schedule.",
            [
                f"Anchor hydration and 10 min daylight within 20 minutes of waking ({wake}).",
                "Protect a 45-minute screen-free wind-down before bedtime to improve rest quality." if sleep_hrs < 7.5 else "Your sleep window supports solid recovery — keep wake-up times steady on weekends.",
                f"Keep scheduled meals unhurried and place a {fitness_lvl}-safe movement block before evening fatigue sets in.",
            ],
        ),
        "nutrition": (
            f"{cuisine_label} & {diet_label.title()} Guidance",
            f"Tailored to {state_label}, {cook_time} cooking time, and ~₹{budget['monthly_inr']:,}/month (~₹{budget['weekly_inr']:,}/week) grocery estimate — plus Indian/Italian/Mexican/Chinese healthy swaps.",
            [
                f"Favor local {state_label} seasonal vegetables, dals/legumes, and whole grains/millets to stay comfortably near ₹{budget['daily_inr']}/day.",
                f"Allergen safeguard: avoid ingredients matching {', '.join(allergies[:4])}." if allergies else "No allergies logged — rotate whole grains, pulses, nuts/seeds, and seasonal fruits for variety.",
                "Use our 4-Cuisine & Diet Focus tab (Indian, Italian, Mexican, Chinese) to swap meals safely without excess oil or sodium.",
            ],
        ),
        "fitness": (
            f"{fitness_lvl.title()} Movement & Yoga Path",
            f"Matched to your {act_lvl} daily activity level and {fitness_lvl} experience" + (" with minor-safe playful movement." if is_minor else "."),
            [
                f"Start with {fitness_lvl}-level workouts 3–4 days/week, keeping tempo controlled and breathing steady.",
                "Pair desk/study posture resets with beginner mobility or Yoga Academy lessons on rest days.",
                "Stop immediately on dizziness or sharp joint pain; review lesson contraindications before deeper poses.",
            ],
        ),
        "mental_wellness": (
            "Calm Check-In & Stress Reset",
            f"Latest mood: {latest_mood.mood_label if latest_mood else 'Not logged yet'} · Latest sleep: {latest_sleep.duration_hours if latest_sleep else sleep_hrs}h.",
            [
                "Try 4–5 minutes of slow 4-4-4-4 box breathing whenever stress feels high.",
                "Log one honest sentence in Know Yourself about what helped or drained your energy today.",
                "For severe distress in India, reach Tele-MANAS anytime at 14416 (free, 24×7) or dial 112.",
            ],
        ),
        "health_card": (
            "Personal Health Card Overview (Non-Clinical)",
            f"Blood group: {hp.blood_group if hp and hp.blood_group else 'Not added'} · "
            + (f"Adult BMI context: {bmi_info['bmi']} kg/m² · " if bmi_info.get("bmi") else "Minor growth safeguard active · ")
            + f"{len(allergies)} allergies · {len(conditions)} conditions · {len(meds)} medications recorded by you.",
            [
                "Keep all self-entered measurements marked as user-entered and share only via expiring doctor links.",
                f"Confirm allergy list ({', '.join(allergies[:3]) if allergies else 'none listed'}) and medication timing at your next clinician visit.",
                "Prepare 2–3 questions for your doctor: sleep quality, seasonal lab check-ups, and safe movement intensity.",
            ],
        ),
    }

    title, summary, recs = fallback_map[payload.domain]
    provider_used = "rule_based_fallback"

    # Enrich via live Gemini when configured
    settings = get_settings()
    if settings.AI_PROVIDER in ("auto", "gemini") and settings.gemini_configured:
        context_block = (
            f"User: {current_user.full_name}, Age: {profile.age_years if profile else 'unset'} (Minor: {is_minor}), "
            f"State: {state_label}, Religion/Culture: {profile.religion if profile and profile.religion else 'unspecified'}, "
            f"Blood Group: {hp.blood_group if hp and hp.blood_group else 'unset'}, "
            f"Adult BMI: {bmi_info.get('bmi') or 'not applied'}, "
            f"Wake: {wake}, Bed: {bed} ({sleep_hrs}h), Status: {profile.work_status if profile else 'unset'}, "
            f"Activity: {act_lvl}, Fitness: {fitness_lvl}, Diet: {diet_label}, Cuisine: {cuisine_label}, "
            f"Cooking time: {cook_time}, Monthly grocery budget: Rs {budget['monthly_inr']}, "
            f"Allergies: {allergies or 'None'}, Conditions: {conditions or 'None'}, Medications: {meds or 'None'}, "
            f"Goals: {goals}, Active routine: {active_routine.name if active_routine else 'None'}, "
            f"Today water: {today_water} ml, Today logged kcal: {today_kcal}, "
            f"Latest sleep log: {latest_sleep.duration_hours if latest_sleep else 'none'}h, "
            f"Latest mood: {latest_mood.mood_label if latest_mood else 'none'}."
        )
        cuisine_hint = (
            "Also draw on balanced Indian/Italian/Mexican/Chinese home-cooked adaptations (curated realistic dishes only, never unsafe diets)."
            if payload.domain == "nutrition"
            else ""
        )
        prompt = (
            f"Return ONLY valid raw JSON (no markdown fences) with keys: "
            f'"title" (max 8 words), "summary" (1 concise personalized sentence), '
            f'"recommendations" (array of exactly 3 practical, non-clinical, actionable bullet strings max 24 words each). '
            f"Focus strictly on domain='{payload.domain}'. Respect minor safeguards (no deficits/adult BMI for minors). "
            f"Never diagnose or prescribe. {cuisine_hint}\n\nProfile context:\n{context_block}"
        )
        try:
            import json
            raw = (await _call_gemini(prompt, [], f"Domain: {payload.domain}")).strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
                raw = raw.strip()
            parsed = json.loads(raw)
            if isinstance(parsed.get("title"), str) and isinstance(parsed.get("recommendations"), list):
                title = parsed["title"][:100]
                summary = str(parsed.get("summary") or summary)[:300]
                recs = [str(x)[:200] for x in parsed["recommendations"][:3] if str(x).strip()]
                provider_used = f"gemini:{settings.GEMINI_MODEL}"
        except Exception:
            provider_used = "rule_based_fallback"

    return {
        "domain": payload.domain,
        "provider_used": provider_used,
        "title": title,
        "summary": summary,
        "recommendations": recs,
        "budget_estimate": budget if payload.domain in ("nutrition", "dashboard") else None,
        "safety_note": (
            "Non-clinical educational guidance shaped by your profile inputs. "
            "Consult a qualified healthcare professional for medical diagnosis, prescriptions, or personal diet therapy."
        ),
    }

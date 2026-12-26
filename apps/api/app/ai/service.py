from __future__ import annotations

import json
from typing import List, Optional

import httpx

from app.ai.rag import retrieve_relevant_knowledge
from app.ai.safety import screen_user_query
from app.core.config import get_settings
from app.models.entities import Recipe
from sqlalchemy.orm import Session

SYSTEM_PROMPT = """You are Swastha AI, the wellness guide inside Swastha Assist ("Ancient wisdom. Modern wellness.").
Rules:
1. Never diagnose diseases, prescribe medication, or recommend dosage changes.
2. Never present Ayurvedic herbs, yoga, or Satvik/Rajsik/Tamsik concepts as proven medical cures; frame them respectfully as traditional, complementary lifestyle practices.
3. Never recommend restrictive diets or weight-loss targets to minors.
4. Keep advice calm, practical, concise, and tailored to everyday Indian lifestyles.
5. Cite the provided verified knowledge sources when answering nutrition or health questions. Do not invent citations.
6. If the user asks about urgent symptoms or distress, encourage professional or emergency care immediately.
"""


def _match_recipes(db: Session, query: str, user_id: Optional[str] = None, limit: int = 3) -> List[Recipe]:
    """Query real database recipes matching user's natural-language query."""
    q = query.lower()
    wants_recipe = any(
        k in q
        for k in [
            "recipe", "satvic", "satvik", "cook", "eat", "meal", "breakfast", "lunch",
            "dinner", "snack", "smoothie", "juice", "soup", "salad", "dessert", "kulfi",
            "momos", "nachos", "chilla", "pancake", "protein", "italian", "mexican", "chinese",
            "diet", "food",
        ]
    )
    if not wants_recipe:
        return []

    base = db.query(Recipe)
    if user_id:
        base = base.filter((Recipe.created_by_user_id.is_(None)) | (Recipe.created_by_user_id == user_id))
    else:
        base = base.filter(Recipe.created_by_user_id.is_(None))
    all_recipes = base.all()

    scored: list[tuple[int, Recipe]] = []
    for r in all_recipes:
        score = 0
        title_l = r.title.lower()
        region_l = r.region.lower()
        notes_l = (r.cooking_notes or "").lower()
        if ("satvic" in q or "satvik" in q) and ("satvic" in region_l or r.traditional_guna == "satvik"):
            score += 4
        for kw in ["italian", "mexican", "chinese", "indian"]:
            if kw in q and kw in region_l:
                score += 5
        for slot_kw, slot_val in [
            ("breakfast", "breakfast"),
            ("morning", "breakfast"),
            ("lunch", "lunch"),
            ("dinner", "dinner"),
            ("snack", "evening_snack"),
            ("evening", "evening_snack"),
            ("drink", "mid_morning"),
            ("juice", "mid_morning"),
            ("smoothie", "mid_morning"),
        ]:
            if slot_kw in q and r.meal_type == slot_val:
                score += 3
        for word in ["smoothie", "juice", "soup", "salad", "momos", "nachos", "kulfi", "chilla", "pancake", "chaat", "pasta", "tofu", "rajma"]:
            if word in q and (word in title_l or word in notes_l):
                score += 6
        if "protein" in q and (r.protein_g_per_serving or 0) >= 10:
            score += 4
        if ("sweet" in q or "dessert" in q) and any(w in title_l for w in ["kulfi", "pancake", "banana", "date"]):
            score += 5
        if score == 0 and any(w in q for w in ["recipe", "eat", "meal", "food", "satvic", "satvik"]):
            score = 1
        if score > 0:
            scored.append((score, r))

    scored.sort(key=lambda x: (-x[0], -(x[1].protein_g_per_serving or 0)))
    return [r for _, r in scored[:limit]]


def _detect_routine_template(query: str) -> tuple[str, str]:
    q = query.lower()
    if any(k in q for k in ["school", "teen"]):
        return "school_student", "School Student Balanced Day"
    if any(k in q for k in ["college", "university", "student", "study", "exam"]):
        return "university_student", "University Student Focus Day"
    if any(k in q for k in ["senior", "elder", "older", "retire"]):
        return "senior_citizen", "Gentle Senior Daily Routine"
    if any(k in q for k in ["night shift", "night-shift", "shift"]):
        return "night_shift_worker", "Night-Shift Recovery Routine"
    if any(k in q for k in ["remote", "wfh", "work from home"]):
        return "remote_worker", "Remote Workday Routine"
    if any(k in q for k in ["homemaker", "home maker", "housewife"]):
        return "homemaker", "Homemaker Balanced Routine"
    return "office_professional", "Balanced Daily Routine"


def _detect_proposed_action(query: str, matched_recipes: List[Recipe]) -> Optional[dict]:
    lowered = query.lower()
    if any(k in lowered for k in ["log water", "drank water", "add water", "drink water", "hydration", "250 ml", "500 ml", "hydrate"]):
        amt = 500 if "500" in lowered else 250
        return {
            "action_type": "log_hydration",
            "label": f"Log +{amt} ml water today",
            "description": "Adds this hydration entry straight to your daily wellness dashboard after you confirm.",
            "requires_confirmation": True,
            "payload": {"amount_ml": amt},
        }
    if matched_recipes and any(k in lowered for k in ["log", "recipe", "satvic", "satvik", "eat", "meal", "breakfast", "lunch", "dinner", "snack", "smoothie", "soup", "salad", "momos", "nachos", "kulfi", "chilla", "protein"]):
        top = matched_recipes[0]
        return {
            "action_type": "log_recipe_to_diary",
            "label": f"Log '{top.title}' to today's Food Diary",
            "description": f"Adds 1 serving (~{int(top.energy_kcal_per_serving or 0)} kcal, {top.protein_g_per_serving or 0}g protein) to {top.meal_type.replace('_', ' ')}.",
            "requires_confirmation": True,
            "payload": {"recipe_id": top.id, "meal_slot": top.meal_type, "servings": 1.0},
        }
    if any(k in lowered for k in ["add recipe", "create recipe", "own recipe", "custom recipe"]):
        return {
            "action_type": "navigate",
            "label": "Open Nutrition → Add Custom Recipe",
            "description": "Add your own family recipe with ingredients, method steps, and macro estimates.",
            "requires_confirmation": False,
            "payload": {"href": "/dashboard/nutrition?tab=satvic"},
        }
    if any(k in lowered for k in ["create a routine", "build a routine", "daily schedule", "plan my day", "routine"]):
        tmpl_key, tmpl_name = _detect_routine_template(lowered)
        return {
            "action_type": "create_routine_template",
            "label": f"Create '{tmpl_name}'",
            "description": "Generates a full personalized daily timeline in My Routine after your confirmation.",
            "requires_confirmation": True,
            "payload": {"template_type": tmpl_key, "name": tmpl_name},
        }
    if any(k in lowered for k in ["add a goal", "wellness goal", "set a goal"]):
        return {
            "action_type": "create_goal",
            "label": "Add a wellness goal",
            "description": "Creates a 30-day habit goal you can track on your dashboard.",
            "requires_confirmation": True,
            "payload": {"title": "Consistent evening wind-down & 7h+ sleep", "category": "sleep", "horizon": "short_term"},
        }
    if any(k in lowered for k in ["grocery list", "shopping list"]):
        return {
            "action_type": "navigate",
            "label": "Open Nutrition & Grocery List",
            "description": "Generate a grocery list directly from your active weekly meal plan.",
            "requires_confirmation": False,
            "payload": {"href": "/dashboard/nutrition?tab=grocery"},
        }
    if any(k in lowered for k in ["yoga", "workout", "exercise", "stretch"]):
        return {
            "action_type": "navigate",
            "label": "Open Physical Fitness & Yoga Academy",
            "description": "Start a guided movement session or continue your yoga lesson.",
            "requires_confirmation": False,
            "payload": {"href": "/dashboard/fitness"},
        }
    if any(k in lowered for k in ["charaka", "ritucharya", "season", "dosha", "rasa", "guna", "agni", "viruddha", "food pairing", "milk and", "honey and", "curd at night", "achara", "mahakashaya", "yavagu", "panchakarma"]):
        return {
            "action_type": "navigate",
            "label": "Open Charaka Samhita Reference Hub",
            "description": "Explore seasonal Ritucharya guidance, 9 rules of eating, the food-pairing checker, and safe paraphrased sutra notes.",
            "requires_confirmation": False,
            "payload": {"href": "/dashboard/charaka"},
        }
    return None


def _rule_based_response(query: str, sources: List[dict], context_summary: str, matched_recipes: List[Recipe]) -> str:
    parts: List[str] = []
    q = query.lower()
    is_summary_q = any(k in q for k in ["summary", "how am i doing", "my progress", "today's stats", "my stats", "dashboard"])

    settings = get_settings()
    if settings.gemini_configured:
        parts.append("Here is interactive guidance from the Swastha Assist local knowledge engine (live Gemini temporarily unavailable — using rule-based fallback).")
    else:
        parts.append(
            "Here is interactive guidance from the Swastha Assist knowledge engine "
            "(Note: Running locally with the deterministic rule-based engine — add a GEMINI_API_KEY in apps/api/.env to enable live Gemini responses)."
        )

    if context_summary:
        parts.append(f"\nYour permitted context used:\n{context_summary}")
    elif is_summary_q:
        parts.append(
            "\nTo summarize your personal progress (sleep, water, meals, mood, and active routine), "
            "enable 'Share my basic preferences' in the sidebar and confirm AI context consent in Settings."
        )

    if matched_recipes:
        parts.append("\nLive recipes from your Swastha Assist kitchen:")
        for r in matched_recipes:
            kcal = f"{int(r.energy_kcal_per_serving)} kcal" if r.energy_kcal_per_serving is not None else "—"
            prot = f"{r.protein_g_per_serving}g protein" if r.protein_g_per_serving is not None else ""
            parts.append(
                f"- {r.title} ({r.region} · {r.meal_type.replace('_', ' ')} · {r.prep_minutes} min · {kcal}, {prot})"
            )
        parts.append("Click Confirm & Apply below to log the top suggestion straight to today's Food Diary, or visit Nutrition → Satvic Gallery to view full photos and add your own recipes.")

    if sources:
        parts.append("\nRelevant reference guidance:")
        for s in sources:
            parts.append(f"- {s['title']} ({s['source_org']}): {s['excerpt']}")
    elif not matched_recipes and not is_summary_q:
        if any(k in q for k in ["sleep", "insomnia", "tired", "rest"]):
            parts.append(
                "\nPractical sleep habits to start with:\n"
                "- Keep a consistent wake-up time every day, including weekends.\n"
                "- Dim bright screens 45–60 minutes before bed.\n"
                "- Avoid caffeine (chai, coffee, cola) within 6 hours of bedtime.\n"
                "- Take the Healthy Sleep Assessment under Health Assessments to track patterns over time."
            )
        elif any(k in q for k in ["water", "hydrat", "thirst"]):
            parts.append(
                "\nHydration tip:\n"
                "- Sip plain water steadily across the day instead of drinking large amounts late at night.\n"
                "- Click Confirm & Apply below to log water directly to your dashboard."
            )
        elif any(k in q for k in ["stress", "anxiety", "calm", "meditation", "breath"]):
            parts.append(
                "\nGentle grounding steps:\n"
                "- Try 4–5 minutes of slow nasal breathing (4s inhale, 4s exhale) in Mental Wellness.\n"
                "- Step away from screens briefly and take a short daylight walk.\n"
                "- Log your daily check-in in Mental Wellness to spot recurring stress triggers."
            )
        elif any(k in q for k in ["yoga", "exercise", "workout", "fitness"]):
            parts.append(
                "\nSustainable movement guidance:\n"
                "- Start at your current comfort level (Beginner / Intermediate / Advanced) and prioritize consistency over intensity.\n"
                "- Pair gentle mobility or walking with structured strength or yoga lessons.\n"
                "- Check precautions and contraindications on every lesson in Physical Fitness & Yoga."
            )
        else:
            parts.append(
                "\nWhere you can go next:\n"
                "- My Routine to structure your day around work, study, or shift hours.\n"
                "- Nutrition & Satvic Gallery to explore 25+ recipes, log meals, or add your own custom recipes.\n"
                "- Health Assessments for the Sleep and Sanitation & Hygiene worksheets.\n"
                "- Digital Health Card to organize your measurements, medications, and reports safely."
            )

    parts.append(
        "\nEducational wellness guidance only — not a medical diagnosis or prescription. "
        "Consult a qualified healthcare professional for persistent symptoms or personal medical decisions."
    )
    return "\n".join(parts)


async def _call_gemini(query: str, sources: List[dict], context_summary: str) -> str:
    settings = get_settings()
    source_block = "\n".join(f"- [{s['title']} | {s['source_org']}]: {s['excerpt']}" for s in sources) or "None matched."
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Permitted user context: {context_summary or 'Not shared'}\n"
        f"Retrieved knowledge sources:\n{source_block}\n\n"
        f"User question: {query}"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent"
    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.post(
            url,
            params={"key": settings.GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
        )
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]


async def generate_assistant_reply(
    db: Session,
    *,
    query: str,
    context_summary: str = "",
    user_id: Optional[str] = None,
) -> dict:
    # Step 1: Safety screening (crisis / emergency / diagnosis boundaries)
    safety = screen_user_query(query)
    if safety.should_escalate:
        resource_lines = "\n".join(f"- **{r['name']}**: {r['phone']} ({r['note']})" for r in safety.resources)
        return {
            "content": f"{safety.message}\n\n{resource_lines}",
            "provider_used": "safety_guardrail",
            "is_safety_escalation": True,
            "sources": [],
            "proposed_action": None,
        }

    # Step 2: RAG knowledge retrieval + live recipe database match
    sources = retrieve_relevant_knowledge(db, query, top_k=4)
    matched_recipes = _match_recipes(db, query, user_id=user_id, limit=3)
    proposed_action = _detect_proposed_action(query, matched_recipes)

    if safety.severity == "medical_boundary":
        extra = ""
        if sources:
            extra = "\n\n**Related educational resources:**\n" + "\n".join(
                f"- **{s['title']}** ({s['source_org']})" for s in sources[:2]
            )
        return {
            "content": safety.message + extra,
            "provider_used": "safety_guardrail",
            "is_safety_escalation": False,
            "sources": sources,
            "proposed_action": None,
        }

    # Step 3: Provider-independent generation (Gemini -> Bedrock -> Rule-Based)
    settings = get_settings()
    if settings.AI_PROVIDER in ("auto", "gemini") and settings.gemini_configured:
        try:
            text = await _call_gemini(query, sources, context_summary)
            return {
                "content": text,
                "provider_used": f"gemini:{settings.GEMINI_MODEL}",
                "is_safety_escalation": False,
                "sources": sources,
                "proposed_action": proposed_action,
            }
        except Exception:
            # Honestly fall back without fabricating a Gemini response
            fallback_text = _rule_based_response(query, sources, context_summary, matched_recipes)
            fallback_text = (
                "Note: The configured Gemini API request could not be completed, "
                "so Swastha Assist switched to the rule-based fallback.\n\n" + fallback_text
            )
            return {
                "content": fallback_text,
                "provider_used": "rule_based_fallback",
                "is_safety_escalation": False,
                "sources": sources,
                "proposed_action": proposed_action,
            }

    # Note: Bedrock adapter interface documented here — requires boto3 + IAM creds
    if settings.AI_PROVIDER == "bedrock" and settings.bedrock_configured:
        msg = (
            "Amazon Bedrock credentials are detected, and the provider slot is wired in `apps/api/app/ai/service.py`, "
            "but live Bedrock invocation requires `boto3` and verified IAM runtime permissions. "
            "Returning deterministic rule-based guidance below.\n\n"
            + _rule_based_response(query, sources, context_summary, matched_recipes)
        )
        return {
            "content": msg,
            "provider_used": "rule_based_fallback",
            "is_safety_escalation": False,
            "sources": sources,
            "proposed_action": proposed_action,
        }

    return {
        "content": _rule_based_response(query, sources, context_summary, matched_recipes),
        "provider_used": "rule_based_fallback",
        "is_safety_escalation": False,
        "sources": sources,
        "proposed_action": proposed_action,
    }


def get_ai_status() -> dict:
    settings = get_settings()
    if settings.gemini_configured and settings.AI_PROVIDER in ("auto", "gemini"):
        active = f"gemini:{settings.GEMINI_MODEL}"
        live_llm = True
    elif settings.bedrock_configured and settings.AI_PROVIDER == "bedrock":
        active = f"bedrock:{settings.BEDROCK_MODEL_ID} (requires boto3 runtime)"
        live_llm = False
    else:
        active = "rule_based_fallback"
        live_llm = False
    return {
        "configured_provider_mode": settings.AI_PROVIDER,
        "active_provider": active,
        "live_llm_enabled": live_llm,
        "gemini_configured": settings.gemini_configured,
        "bedrock_configured": settings.bedrock_configured,
        "rag_mode": "token_cosine_local (pgvector-ready on PostgreSQL)",
    }

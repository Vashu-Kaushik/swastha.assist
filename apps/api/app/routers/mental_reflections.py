from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Dict, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.safety import INDIA_CRISIS_HELPLINES, screen_distress_text
from app.ai.service import _call_gemini
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    AssessmentResponse,
    AssessmentResult,
    MeditationSession,
    MoodLog,
    Questionnaire,
    QuestionnaireVersion,
    ReflectionEntry,
    User,
)
from app.services.assessment_scorer import score_assessment

router = APIRouter(tags=["Mental Wellness, Know Yourself & Assessments"])


class MoodLogCreate(BaseModel):
    mood_label: str = Field(min_length=2, max_length=40)
    mood_score: int = Field(ge=1, le=5)
    energy_level: int = Field(ge=1, le=5, default=3)
    stress_level: int = Field(ge=1, le=5, default=3)
    sleep_quality: Optional[int] = Field(default=None, ge=1, le=5)
    notes: Optional[str] = None


class MeditationCreate(BaseModel):
    practice_name: str = Field(min_length=2, max_length=180)
    practice_type: str = "breathing"
    duration_minutes: int = Field(ge=1, le=120, default=5)


class ReflectionCreate(BaseModel):
    category: str = Field(min_length=2, max_length=60)
    cadence: str = "ad_hoc"
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=2)
    entry_date: Optional[date] = None


class ReflectionUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    content: Optional[str] = Field(default=None, min_length=2)
    category: Optional[str] = None


class AssessmentSaveRequest(BaseModel):
    answers: Dict[str, object]
    submit: bool = False


GUIDED_PRACTICES = [
    {
        "id": "box-breathing",
        "title": "Box Breathing (4–4–4–4)",
        "type": "breathing",
        "traditional": False,
        "duration_minutes": 4,
        "description": "A steady, neutral breathing cadence to help slow a racing mind before work, study, or sleep.",
        "steps": [
            "Sit comfortably with shoulders relaxed and jaw unclenched.",
            "Inhale quietly through the nose for 4 seconds.",
            "Pause comfortably for 4 seconds (skip the hold if uncomfortable).",
            "Exhale gently for 4 seconds.",
            "Rest empty for 4 seconds, then repeat for 4–6 rounds.",
        ],
        "audio_note": "Guided text & live visual timer (no pre-recorded audio bundled).",
    },
    {
        "id": "body-scan-rest",
        "title": "Quiet Evening Body Scan",
        "type": "relaxation",
        "traditional": False,
        "duration_minutes": 8,
        "description": "Notice and soften tension from toes upward to prepare gently for rest.",
        "steps": [
            "Lie down or sit supported in a dimly lit space.",
            "Bring gentle attention to your feet and calves; release unnecessary holding.",
            "Move awareness slowly through legs, hips, belly, chest, shoulders, jaw, and forehead.",
            "Rest with three unhurried natural breaths.",
        ],
        "audio_note": "Guided text practice.",
    },
    {
        "id": "anulom-vilom-calm",
        "title": "Gentle Anulom Vilom (Alternate Nostril)",
        "type": "pranayama",
        "traditional": True,
        "duration_minutes": 6,
        "description": "Optional traditional yogic breathing practice emphasizing quiet, balanced nasal breaths without forceful retention.",
        "steps": [
            "Sit upright on a mat or sturdy chair.",
            "Close right nostril lightly; inhale softly through the left.",
            "Close left nostril; exhale gently through the right.",
            "Inhale through the right, then switch and exhale softly through the left.",
        ],
        "audio_note": "Optional cultural/contemplative text guide.",
    },
    {
        "id": "chin-mudra-pause",
        "title": "Chin Mudra & Quiet Focus Pause",
        "type": "mudra_meditation",
        "traditional": True,
        "duration_minutes": 5,
        "description": "Optional traditional hand posture (thumb and index finger resting lightly together) paired with mindful stillness.",
        "steps": [
            "Rest palms upward on thighs with thumb and index fingertips lightly touching.",
            "Soften gaze downward or close eyes comfortably.",
            "Silently count ten natural exhales; restart gently whenever thoughts wander.",
        ],
        "audio_note": "Optional contemplative text guide.",
    },
    {
        "id": "om-hum-grounding",
        "title": "Mantra / Humming Exhale (Bhramari-inspired)",
        "type": "mantra_meditation",
        "traditional": True,
        "duration_minutes": 5,
        "description": "Optional sound-based relaxation using a soft, comfortable humming exhale or a chosen calm phrase.",
        "steps": [
            "Inhale smoothly through your nose.",
            "Exhale slowly with a gentle, low humming sound (or silently repeat a calming word of your choice).",
            "Repeat 5–8 rounds and pause in quiet stillness afterward.",
        ],
        "audio_note": "Optional cultural/spiritual practice — fully optional.",
    },
]


@router.get("/mental-wellness/practices")
def list_guided_practices():
    return {
        "practices": GUIDED_PRACTICES,
        "crisis_resources": INDIA_CRISIS_HELPLINES,
    }


@router.get("/mental-wellness/mood-logs")
def list_mood_logs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    logs = db.query(MoodLog).filter(MoodLog.user_id == current_user.id).order_by(MoodLog.logged_at.desc()).limit(30).all()
    sessions = db.query(MeditationSession).filter(MeditationSession.user_id == current_user.id).order_by(MeditationSession.completed_at.desc()).limit(20).all()
    return {
        "mood_logs": [
            {
                "id": l.id, "mood_label": l.mood_label, "mood_score": l.mood_score,
                "energy_level": l.energy_level, "stress_level": l.stress_level,
                "sleep_quality": l.sleep_quality, "notes": l.notes,
                "distress_flag": l.distress_flag, "logged_at": l.logged_at.isoformat(),
            }
            for l in logs
        ],
        "meditation_sessions": [
            {
                "id": s.id, "practice_name": s.practice_name, "practice_type": s.practice_type,
                "duration_minutes": s.duration_minutes, "completed_at": s.completed_at.isoformat(),
            }
            for s in sessions
        ],
        "privacy_note": "Mental wellness entries are strictly private and are never automatically shared with family members or caregivers.",
    }


@router.post("/mental-wellness/mood-logs", status_code=201)
def create_mood_log(payload: MoodLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    distress = screen_distress_text(payload.notes or "")
    entry = MoodLog(
        user_id=current_user.id,
        mood_label=payload.mood_label.strip(),
        mood_score=payload.mood_score,
        energy_level=payload.energy_level,
        stress_level=payload.stress_level,
        sleep_quality=payload.sleep_quality,
        notes=payload.notes,
        distress_flag=distress,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {
        "id": entry.id,
        "mood_label": entry.mood_label,
        "mood_score": entry.mood_score,
        "distress_escalation": distress,
        "support_resources": INDIA_CRISIS_HELPLINES if distress else [],
        "logged_at": entry.logged_at.isoformat(),
    }


@router.post("/mental-wellness/meditation-sessions", status_code=201)
def log_meditation_session(payload: MeditationCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = MeditationSession(
        user_id=current_user.id,
        practice_name=payload.practice_name,
        practice_type=payload.practice_type,
        duration_minutes=payload.duration_minutes,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"id": s.id, "practice_name": s.practice_name, "duration_minutes": s.duration_minutes}


# --- Know Yourself (Intrapersonal Development) ---

@router.get("/reflections")
def list_reflections(category: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(ReflectionEntry).filter(ReflectionEntry.user_id == current_user.id)
    if category:
        q = q.filter(ReflectionEntry.category == category)
    rows = q.order_by(ReflectionEntry.entry_date.desc(), ReflectionEntry.created_at.desc()).all()
    return [
        {
            "id": r.id, "category": r.category, "cadence": r.cadence,
            "title": r.title, "content": r.content, "entry_date": str(r.entry_date),
        }
        for r in rows
    ]


@router.post("/reflections", status_code=201)
def create_reflection(payload: ReflectionCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = ReflectionEntry(
        user_id=current_user.id, category=payload.category, cadence=payload.cadence,
        title=payload.title.strip(), content=payload.content.strip(),
        entry_date=payload.entry_date or date.today(),
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return {"id": r.id, "category": r.category, "cadence": r.cadence, "title": r.title, "content": r.content, "entry_date": str(r.entry_date)}


@router.put("/reflections/{entry_id}")
def update_reflection(entry_id: str, payload: ReflectionUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(ReflectionEntry).filter(ReflectionEntry.id == entry_id, ReflectionEntry.user_id == current_user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Reflection entry not found.")
    if payload.title is not None:
        r.title = payload.title.strip()
    if payload.content is not None:
        r.content = payload.content.strip()
    if payload.category is not None:
        r.category = payload.category
    db.commit()
    return {"id": r.id, "title": r.title, "content": r.content, "category": r.category}


@router.delete("/reflections/{entry_id}")
def delete_reflection(entry_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(ReflectionEntry).filter(ReflectionEntry.id == entry_id, ReflectionEntry.user_id == current_user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Reflection entry not found.")
    db.delete(r)
    db.commit()
    return {"message": "Reflection deleted."}


# --- Versioned Health Assessments (Healthy Sleep Form & Sanitation/Hygiene Form) ---

@router.get("/assessments/questionnaires")
def list_questionnaires(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Questionnaire).order_by(Questionnaire.title).all()
    out = []
    for q in items:
        ver = db.query(QuestionnaireVersion).filter(
            QuestionnaireVersion.questionnaire_id == q.id, QuestionnaireVersion.is_current == True  # noqa: E712
        ).first()
        draft = db.query(AssessmentResponse).filter(
            AssessmentResponse.user_id == current_user.id,
            AssessmentResponse.questionnaire_id == q.id,
            AssessmentResponse.status == "draft",
        ).order_by(AssessmentResponse.updated_at.desc()).first()
        history = (
            db.query(AssessmentResponse, AssessmentResult)
            .join(AssessmentResult, AssessmentResult.response_id == AssessmentResponse.id)
            .filter(AssessmentResponse.user_id == current_user.id, AssessmentResponse.questionnaire_id == q.id)
            .order_by(AssessmentResponse.submitted_at.desc())
            .limit(10)
            .all()
        )
        out.append({
            "id": q.id,
            "slug": q.slug,
            "title": q.title,
            "category": q.category,
            "description": q.description,
            "instrument_type": q.instrument_type,
            "disclaimer": q.disclaimer,
            "version_number": ver.version_number if ver else 1,
            "questions": [
                {
                    "key": qq.key, "prompt": qq.prompt, "input_type": qq.input_type,
                    "options": qq.options_json, "conditional": qq.conditional_json, "required": qq.required,
                }
                for qq in (ver.questions if ver else [])
            ],
            "draft_answers": draft.answers_json if draft else {},
            "history": [
                {
                    "response_id": resp.id,
                    "submitted_at": resp.submitted_at.isoformat() if resp.submitted_at else None,
                    "score": res.score,
                    "max_score": res.max_score,
                    "band_label": res.band_label,
                    "scoring_explanation": res.scoring_explanation,
                    "recommendations": res.recommendations_json,
                }
                for resp, res in history
            ],
        })
    return out


@router.post("/assessments/{slug}/save")
async def save_or_submit_assessment(
    slug: str,
    payload: AssessmentSaveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Questionnaire).filter(Questionnaire.slug == slug).first()
    if not q:
        raise HTTPException(status_code=404, detail="Assessment questionnaire not found.")
    ver = db.query(QuestionnaireVersion).filter(
        QuestionnaireVersion.questionnaire_id == q.id, QuestionnaireVersion.is_current == True  # noqa: E712
    ).first()
    if not ver:
        raise HTTPException(status_code=400, detail="No active version for this questionnaire.")

    if not payload.submit:
        draft = db.query(AssessmentResponse).filter(
            AssessmentResponse.user_id == current_user.id,
            AssessmentResponse.questionnaire_id == q.id,
            AssessmentResponse.status == "draft",
        ).first()
        if draft:
            draft.answers_json = payload.answers
        else:
            draft = AssessmentResponse(
                user_id=current_user.id, questionnaire_id=q.id, version_id=ver.id,
                status="draft", answers_json=payload.answers,
            )
            db.add(draft)
        db.commit()
        return {"status": "draft_saved", "response_id": draft.id}

    resp = AssessmentResponse(
        user_id=current_user.id,
        questionnaire_id=q.id,
        version_id=ver.id,
        status="submitted",
        answers_json=payload.answers,
        submitted_at=datetime.now(timezone.utc),
    )
    db.add(resp)
    db.flush()

    scored = score_assessment(q.slug, payload.answers)

    # Optionally enrich recommendations with live Gemini personalized guidance (graceful fallback)
    settings = get_settings()
    if settings.AI_PROVIDER in ("auto", "gemini") and settings.gemini_configured:
        try:
            prompt_query = (
                f"A user completed the '{q.title}' worksheet with a non-clinical score of "
                f"{scored['score']}/{scored['max_score']} ({scored['band_label']}). "
                f"Their submitted answers: {payload.answers}. "
                f"Give 3 short, practical, supportive, non-diagnostic next-step habits tailored to their exact answers. "
                f"No markdown headers, max 90 words."
            )
            ai_summary = await _call_gemini(prompt_query, [], f"Assessment: {q.title}")
            scored["ai_guidance"] = ai_summary.strip()
        except Exception:
            scored["ai_guidance"] = None

    res = AssessmentResult(
        response_id=resp.id,
        user_id=current_user.id,
        score=scored["score"],
        max_score=scored["max_score"],
        band_label=scored["band_label"],
        scoring_explanation=scored["scoring_explanation"],
        recommendations_json=scored["recommendations"],
    )
    db.add(res)
    # Remove old draft once submitted
    db.query(AssessmentResponse).filter(
        AssessmentResponse.user_id == current_user.id,
        AssessmentResponse.questionnaire_id == q.id,
        AssessmentResponse.status == "draft",
    ).delete()
    db.commit()
    return {
        "status": "submitted",
        "response_id": resp.id,
        "result": scored,
    }

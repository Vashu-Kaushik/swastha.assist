from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import Routine, RoutineActivity, RoutineCompletionLog, User
from app.services.wellness_engine import (
    ROUTINE_TEMPLATES,
    analyze_routine_activities,
    calculate_duration_minutes,
)

router = APIRouter(prefix="/routines", tags=["Routine Planner"])


class RoutineCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    template_type: Optional[str] = None
    day_of_week: str = "weekday"


class ActivityCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    category: str = "routine"
    start_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    is_recurring: bool = True
    reminder_enabled: bool = False
    notes: Optional[str] = None


class ActivityUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=180)
    category: Optional[str] = None
    start_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    end_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    reminder_enabled: Optional[bool] = None
    notes: Optional[str] = None
    sort_order: Optional[int] = None


class CompletionToggleRequest(BaseModel):
    log_date: Optional[date] = None
    completed: bool = True


def _serialize_routine(db: Session, routine: Routine, user_id: str) -> dict:
    today = date.today()
    acts = (
        db.query(RoutineActivity)
        .filter(RoutineActivity.routine_id == routine.id)
        .order_by(RoutineActivity.start_time, RoutineActivity.sort_order)
        .all()
    )
    comp_ids = {
        c.activity_id
        for c in db.query(RoutineCompletionLog).filter(
            RoutineCompletionLog.user_id == user_id,
            RoutineCompletionLog.log_date == today,
            RoutineCompletionLog.completed == True,  # noqa: E712
        ).all()
    }
    return {
        "id": routine.id,
        "name": routine.name,
        "template_type": routine.template_type,
        "day_of_week": routine.day_of_week,
        "is_active": routine.is_active,
        "activities": [
            {
                "id": a.id,
                "title": a.title,
                "category": a.category,
                "start_time": a.start_time,
                "end_time": a.end_time,
                "duration_minutes": a.duration_minutes,
                "is_recurring": a.is_recurring,
                "reminder_enabled": a.reminder_enabled,
                "notes": a.notes,
                "completed_today": a.id in comp_ids,
            }
            for a in acts
        ],
        "analysis": analyze_routine_activities(acts),
    }


@router.get("/templates")
def get_templates():
    return [
        {"key": k, "label": v["label"], "description": v["description"], "activity_count": len(v["activities"])}
        for k, v in ROUTINE_TEMPLATES.items()
    ]


@router.get("")
def list_routines(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    routines = db.query(Routine).filter(Routine.user_id == current_user.id).order_by(Routine.created_at.desc()).all()
    return [_serialize_routine(db, r, current_user.id) for r in routines]


@router.post("", status_code=201)
def create_routine(payload: RoutineCreateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Mark existing routines inactive if creating from template so dashboard highlights the newest plan
    db.query(Routine).filter(Routine.user_id == current_user.id).update({"is_active": False})
    r = Routine(
        user_id=current_user.id,
        name=payload.name.strip(),
        template_type=payload.template_type,
        day_of_week=payload.day_of_week,
        is_active=True,
    )
    db.add(r)
    db.flush()

    if payload.template_type and payload.template_type in ROUTINE_TEMPLATES:
        for idx, (title, cat, st, en) in enumerate(ROUTINE_TEMPLATES[payload.template_type]["activities"]):
            db.add(RoutineActivity(
                routine_id=r.id,
                user_id=current_user.id,
                title=title,
                category=cat,
                start_time=st,
                end_time=en,
                duration_minutes=calculate_duration_minutes(st, en),
                sort_order=idx,
            ))

    db.commit()
    return _serialize_routine(db, r, current_user.id)


@router.post("/{routine_id}/duplicate", status_code=201)
def duplicate_routine(routine_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    src = db.query(Routine).filter(Routine.id == routine_id, Routine.user_id == current_user.id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Routine not found.")
    copy = Routine(
        user_id=current_user.id,
        name=f"{src.name} (Copy)",
        template_type=src.template_type,
        day_of_week=src.day_of_week,
        is_active=False,
    )
    db.add(copy)
    db.flush()
    for a in src.activities:
        db.add(RoutineActivity(
            routine_id=copy.id, user_id=current_user.id, title=a.title, category=a.category,
            start_time=a.start_time, end_time=a.end_time, duration_minutes=a.duration_minutes,
            is_recurring=a.is_recurring, reminder_enabled=a.reminder_enabled, notes=a.notes, sort_order=a.sort_order,
        ))
    db.commit()
    return _serialize_routine(db, copy, current_user.id)


@router.post("/{routine_id}/activate")
def activate_routine(routine_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    src = db.query(Routine).filter(Routine.id == routine_id, Routine.user_id == current_user.id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Routine not found.")
    db.query(Routine).filter(Routine.user_id == current_user.id).update({"is_active": False})
    src.is_active = True
    db.commit()
    return _serialize_routine(db, src, current_user.id)


@router.delete("/{routine_id}")
def delete_routine(routine_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    src = db.query(Routine).filter(Routine.id == routine_id, Routine.user_id == current_user.id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Routine not found.")
    db.delete(src)
    db.commit()
    return {"message": "Routine deleted."}


@router.post("/{routine_id}/activities", status_code=201)
def add_activity(routine_id: str, payload: ActivityCreateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(Routine).filter(Routine.id == routine_id, Routine.user_id == current_user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Routine not found.")
    dur = calculate_duration_minutes(payload.start_time, payload.end_time)
    act = RoutineActivity(
        routine_id=r.id, user_id=current_user.id, title=payload.title.strip(), category=payload.category,
        start_time=payload.start_time, end_time=payload.end_time, duration_minutes=dur,
        is_recurring=payload.is_recurring, reminder_enabled=payload.reminder_enabled, notes=payload.notes,
    )
    db.add(act)
    db.commit()
    return _serialize_routine(db, r, current_user.id)


@router.patch("/activities/{activity_id}")
def update_activity(activity_id: str, payload: ActivityUpdateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    act = db.query(RoutineActivity).filter(RoutineActivity.id == activity_id, RoutineActivity.user_id == current_user.id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Activity not found.")
    if payload.title is not None:
        act.title = payload.title.strip()
    if payload.category is not None:
        act.category = payload.category
    if payload.start_time is not None:
        act.start_time = payload.start_time
    if payload.end_time is not None:
        act.end_time = payload.end_time
    if payload.reminder_enabled is not None:
        act.reminder_enabled = payload.reminder_enabled
    if payload.notes is not None:
        act.notes = payload.notes
    if payload.sort_order is not None:
        act.sort_order = payload.sort_order
    act.duration_minutes = calculate_duration_minutes(act.start_time, act.end_time)
    db.commit()
    r = db.query(Routine).filter(Routine.id == act.routine_id).first()
    return _serialize_routine(db, r, current_user.id)


@router.delete("/activities/{activity_id}")
def delete_activity(activity_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    act = db.query(RoutineActivity).filter(RoutineActivity.id == activity_id, RoutineActivity.user_id == current_user.id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Activity not found.")
    rid = act.routine_id
    db.delete(act)
    db.commit()
    r = db.query(Routine).filter(Routine.id == rid).first()
    return _serialize_routine(db, r, current_user.id) if r else {"message": "Deleted."}


@router.post("/activities/{activity_id}/toggle")
def toggle_activity_completion(activity_id: str, payload: CompletionToggleRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    act = db.query(RoutineActivity).filter(RoutineActivity.id == activity_id, RoutineActivity.user_id == current_user.id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Activity not found.")
    ld = payload.log_date or date.today()
    existing = db.query(RoutineCompletionLog).filter(
        RoutineCompletionLog.activity_id == act.id, RoutineCompletionLog.log_date == ld
    ).first()
    if existing:
        existing.completed = payload.completed
    else:
        db.add(RoutineCompletionLog(activity_id=act.id, user_id=current_user.id, log_date=ld, completed=payload.completed))
    db.commit()
    return {"activity_id": act.id, "log_date": str(ld), "completed": payload.completed}


@router.get("/{routine_id}/export-ics")
def export_routine_ics(routine_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(Routine).filter(Routine.id == routine_id, Routine.user_id == current_user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Routine not found.")
    today_str = datetime.now().strftime("%Y%m%d")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Swastha Assist//Routine Planner//EN"]
    for a in r.activities:
        sh, sm = a.start_time.split(":")
        eh, em = a.end_time.split(":")
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{a.id}@swastha-assist",
            f"SUMMARY:{a.title}",
            f"DTSTART:{today_str}T{sh}{sm}00",
            f"DTEND:{today_str}T{eh}{em}00",
            f"RRULE:FREQ=DAILY",
            f"DESCRIPTION:Category: {a.category}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    ics = "\r\n".join(lines)
    return Response(
        content=ics,
        media_type="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="swastha-routine.ics"'},
    )

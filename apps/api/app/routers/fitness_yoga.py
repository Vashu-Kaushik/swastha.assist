from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    LessonProgress,
    User,
    WorkoutLog,
    WorkoutProgram,
    YogaCourse,
    YogaLesson,
)

router = APIRouter(tags=["Physical Fitness & Yoga Academy"])


class WorkoutLogCreate(BaseModel):
    program_id: Optional[str] = None
    session_title: str = Field(min_length=2, max_length=180)
    duration_minutes: int = Field(ge=1, le=300)
    perceived_effort: Optional[int] = Field(default=None, ge=1, le=5)
    notes: Optional[str] = None


class LessonProgressToggle(BaseModel):
    completed: bool = True
    saved: Optional[bool] = None


@router.get("/fitness/programs")
def list_workout_programs(level: Optional[str] = None, category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(WorkoutProgram)
    if level:
        q = q.filter(WorkoutProgram.level == level)
    if category:
        q = q.filter(WorkoutProgram.category == category)
    programs = q.order_by(WorkoutProgram.level, WorkoutProgram.title).all()
    return [
        {
            "id": p.id,
            "title": p.title,
            "category": p.category,
            "level": p.level,
            "duration_minutes": p.duration_minutes,
            "equipment_needed": p.equipment_needed,
            "description": p.description,
            "safety_notes": p.safety_notes,
            "sessions": [
                {
                    "id": s.id,
                    "title": s.title,
                    "day_number": s.day_number,
                    "duration_minutes": s.duration_minutes,
                    "exercises": [
                        {
                            "id": e.id,
                            "name": e.name,
                            "sets": e.sets,
                            "reps_or_duration": e.reps_or_duration,
                            "rest_seconds": e.rest_seconds,
                            "instructions": e.instructions,
                            "alternative": e.alternative,
                            "safety_precaution": e.safety_precaution,
                        }
                        for e in s.exercises
                    ],
                }
                for s in p.sessions
            ],
        }
        for p in programs
    ]


@router.get("/fitness/logs")
def list_workout_logs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    logs = db.query(WorkoutLog).filter(WorkoutLog.user_id == current_user.id).order_by(WorkoutLog.logged_at.desc()).limit(30).all()
    return [
        {
            "id": l.id,
            "program_id": l.program_id,
            "session_title": l.session_title,
            "duration_minutes": l.duration_minutes,
            "perceived_effort": l.perceived_effort,
            "notes": l.notes,
            "logged_at": l.logged_at.isoformat(),
        }
        for l in logs
    ]


@router.post("/fitness/logs", status_code=201)
def create_workout_log(payload: WorkoutLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = WorkoutLog(
        user_id=current_user.id,
        program_id=payload.program_id,
        session_title=payload.session_title.strip(),
        duration_minutes=payload.duration_minutes,
        perceived_effort=payload.perceived_effort,
        notes=payload.notes,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return {"id": log.id, "session_title": log.session_title, "duration_minutes": log.duration_minutes, "logged_at": log.logged_at.isoformat()}


@router.get("/yoga/courses")
def list_yoga_courses(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    courses = db.query(YogaCourse).order_by(YogaCourse.level, YogaCourse.title).all()
    progress_rows = db.query(LessonProgress).filter(LessonProgress.user_id == current_user.id).all()
    prog_map = {p.lesson_id: p for p in progress_rows}

    result = []
    for c in courses:
        lessons_data = []
        done_count = 0
        for l in c.lessons:
            pr = prog_map.get(l.id)
            completed = bool(pr.completed) if pr else False
            saved = bool(pr.saved) if pr else False
            if completed:
                done_count += 1
            lessons_data.append({
                "id": l.id,
                "day_number": l.day_number,
                "asana_name": l.asana_name,
                "sanskrit_name": l.sanskrit_name,
                "difficulty": l.difficulty,
                "duration_minutes": l.duration_minutes,
                "instructions": l.instructions_json,
                "safety_precautions": l.safety_precautions,
                "contraindications": l.contraindications,
                "completed": completed,
                "saved": saved,
            })
        result.append({
            "id": c.id,
            "title": c.title,
            "category": c.category,
            "level": c.level,
            "total_days": c.total_days,
            "description": c.description,
            "safety_notice": c.safety_notice,
            "completed_lessons": done_count,
            "total_lessons": len(lessons_data),
            "lessons": lessons_data,
        })
    return result


@router.post("/yoga/lessons/{lesson_id}/progress")
def toggle_lesson_progress(
    lesson_id: str,
    payload: LessonProgressToggle,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lesson = db.query(YogaLesson).filter(YogaLesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Yoga lesson not found.")
    existing = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id, LessonProgress.lesson_id == lesson.id
    ).first()
    if existing:
        existing.completed = payload.completed
        if payload.saved is not None:
            existing.saved = payload.saved
        if payload.completed:
            existing.completed_at = datetime.now(timezone.utc)
    else:
        db.add(LessonProgress(
            user_id=current_user.id,
            course_id=lesson.course_id,
            lesson_id=lesson.id,
            completed=payload.completed,
            saved=bool(payload.saved) if payload.saved is not None else False,
        ))
    db.commit()
    return {"lesson_id": lesson.id, "completed": payload.completed}

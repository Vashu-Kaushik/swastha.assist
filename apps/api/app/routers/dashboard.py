from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    AssessmentResponse,
    AssessmentResult,
    Habit,
    HabitLog,
    HealthMeasurement,
    HydrationLog,
    LessonProgress,
    MealPlan,
    MealPlanItem,
    MoodLog,
    Notification,
    ReminderPreference,
    Routine,
    RoutineActivity,
    RoutineCompletionLog,
    SleepLog,
    User,
    UserPreference,
    WellnessGoal,
    WorkoutLog,
    YogaCourse,
    YogaLesson,
)

router = APIRouter(tags=["Dashboard, Habits, Goals & Analytics"])


class SleepLogCreate(BaseModel):
    log_date: Optional[date] = None
    bedtime: Optional[str] = None
    wake_time: Optional[str] = None
    duration_hours: float = Field(ge=0.5, le=20.0)
    quality_rating: int = Field(ge=1, le=5, default=3)
    notes: Optional[str] = None


class HydrationLogCreate(BaseModel):
    amount_ml: int = Field(ge=50, le=3000)
    log_date: Optional[date] = None


class HabitCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    category: str = "routine"
    target_days_per_week: int = Field(ge=1, le=7, default=7)
    reminder_time: Optional[str] = None


class HabitToggleRequest(BaseModel):
    log_date: Optional[date] = None
    completed: bool = True


class GoalCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    category: str = "routine"
    horizon: str = "short_term"
    description: Optional[str] = None
    target_date: Optional[date] = None
    milestones_json: List[dict] = Field(default_factory=list)


class GoalUpdate(BaseModel):
    progress_percent: Optional[int] = Field(default=None, ge=0, le=100)
    status: Optional[str] = None
    milestones_json: Optional[List[dict]] = None


class ReminderPrefUpdate(BaseModel):
    in_app_enabled: Optional[bool] = None
    email_opt_in: Optional[bool] = None
    push_opt_in: Optional[bool] = None
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None
    timezone: Optional[str] = None


@router.get("/dashboard/summary")
def get_dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    week_ago = today - timedelta(days=6)
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    hydration_goal = prefs.daily_hydration_goal_ml if prefs else 2200

    # Active routine preview
    active_routine = db.query(Routine).filter(Routine.user_id == current_user.id, Routine.is_active == True).first()  # noqa: E712
    routine_items = []
    if active_routine:
        acts = db.query(RoutineActivity).filter(RoutineActivity.routine_id == active_routine.id).order_by(RoutineActivity.start_time).all()
        comp_ids = {
            c.activity_id
            for c in db.query(RoutineCompletionLog).filter(
                RoutineCompletionLog.user_id == current_user.id,
                RoutineCompletionLog.log_date == today,
                RoutineCompletionLog.completed == True,  # noqa: E712
            ).all()
        }
        routine_items = [
            {
                "id": a.id,
                "title": a.title,
                "category": a.category,
                "start_time": a.start_time,
                "end_time": a.end_time,
                "duration_minutes": a.duration_minutes,
                "completed": a.id in comp_ids,
            }
            for a in acts
        ]

    # Today's hydration
    today_hydration = sum(
        h.amount_ml
        for h in db.query(HydrationLog).filter(HydrationLog.user_id == current_user.id, HydrationLog.log_date == today).all()
    )

    # Latest sleep
    latest_sleep = db.query(SleepLog).filter(SleepLog.user_id == current_user.id).order_by(SleepLog.log_date.desc()).first()

    # Latest mood
    latest_mood = db.query(MoodLog).filter(MoodLog.user_id == current_user.id).order_by(MoodLog.logged_at.desc()).first()

    # Weekly habit consistency (transparent non-clinical ratio!)
    habits = db.query(Habit).filter(Habit.user_id == current_user.id, Habit.is_active == True).all()  # noqa: E712
    completed_logs_7d = db.query(HabitLog).filter(
        HabitLog.user_id == current_user.id,
        HabitLog.log_date >= week_ago,
        HabitLog.completed == True,  # noqa: E712
    ).count()
    expected_logs_7d = sum(h.target_days_per_week for h in habits)
    consistency_pct = round(min(100.0, (completed_logs_7d / expected_logs_7d) * 100.0)) if expected_logs_7d > 0 else None

    # Today's meal plan preview
    active_mp = db.query(MealPlan).filter(MealPlan.user_id == current_user.id, MealPlan.is_active == True).first()  # noqa: E712
    today_meals = []
    if active_mp:
        day_idx = today.weekday()
        items = db.query(MealPlanItem).filter(MealPlanItem.meal_plan_id == active_mp.id, MealPlanItem.day_index == day_idx).all()
        today_meals = [
            {
                "id": it.id,
                "meal_slot": it.meal_slot,
                "title": it.recipe.title if it.recipe else it.custom_meal_name,
                "prep_minutes": it.recipe.prep_minutes if it.recipe else None,
                "completed": it.completed,
            }
            for it in items
        ]

    # Yoga progress preview
    yoga_course = db.query(YogaCourse).first()
    yoga_preview = None
    if yoga_course:
        total_lessons = db.query(YogaLesson).filter(YogaLesson.course_id == yoga_course.id).count()
        done_lessons = db.query(LessonProgress).filter(
            LessonProgress.user_id == current_user.id,
            LessonProgress.course_id == yoga_course.id,
            LessonProgress.completed == True,  # noqa: E712
        ).count()
        yoga_preview = {
            "course_id": yoga_course.id,
            "title": yoga_course.title,
            "completed_lessons": done_lessons,
            "total_lessons": total_lessons,
        }

    # Recent health measurements
    recent_vitals = db.query(HealthMeasurement).filter(
        HealthMeasurement.user_id == current_user.id
    ).order_by(HealthMeasurement.measured_at.desc()).limit(4).all()

    unread_notifs = db.query(Notification).filter(
        Notification.user_id == current_user.id, Notification.is_read == False  # noqa: E712
    ).count()

    return {
        "greeting_name": current_user.full_name.split()[0],
        "is_demo": current_user.is_demo,
        "date": str(today),
        "routine": {
            "name": active_routine.name if active_routine else None,
            "items": routine_items,
            "completed_count": sum(1 for x in routine_items if x["completed"]),
            "total_count": len(routine_items),
        },
        "hydration": {
            "today_ml": today_hydration,
            "goal_ml": hydration_goal,
        },
        "latest_sleep": {
            "log_date": str(latest_sleep.log_date),
            "duration_hours": latest_sleep.duration_hours,
            "quality_rating": latest_sleep.quality_rating,
        } if latest_sleep else None,
        "latest_mood": {
            "mood_label": latest_mood.mood_label,
            "mood_score": latest_mood.mood_score,
            "energy_level": latest_mood.energy_level,
            "stress_level": latest_mood.stress_level,
            "logged_at": latest_mood.logged_at.isoformat(),
        } if latest_mood else None,
        "habit_consistency": {
            "percentage": consistency_pct,
            "completed_7d": completed_logs_7d,
            "expected_7d": expected_logs_7d,
            "label": "Non-clinical weekly consistency of your selected habits",
        },
        "today_meals": today_meals,
        "yoga_preview": yoga_preview,
        "recent_measurements": [
            {
                "id": m.id,
                "measurement_type": m.measurement_type,
                "value_primary": m.value_primary,
                "value_secondary": m.value_secondary,
                "unit": m.unit,
                "verified_clinically": m.verified_clinically,
                "measured_at": m.measured_at.isoformat(),
            }
            for m in recent_vitals
        ],
        "unread_notifications": unread_notifs,
        "habits_today": [
            {
                "id": h.id,
                "title": h.title,
                "category": h.category,
                "completed_today": db.query(HabitLog).filter(
                    HabitLog.habit_id == h.id, HabitLog.log_date == today, HabitLog.completed == True  # noqa: E712
                ).first() is not None,
            }
            for h in habits
        ],
    }


@router.post("/dashboard/sleep", status_code=201)
def log_sleep(payload: SleepLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = SleepLog(
        user_id=current_user.id,
        log_date=payload.log_date or date.today(),
        bedtime=payload.bedtime,
        wake_time=payload.wake_time,
        duration_hours=payload.duration_hours,
        quality_rating=payload.quality_rating,
        notes=payload.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "log_date": str(entry.log_date), "duration_hours": entry.duration_hours, "quality_rating": entry.quality_rating}


@router.post("/dashboard/hydration", status_code=201)
def log_hydration(payload: HydrationLogCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = HydrationLog(
        user_id=current_user.id,
        log_date=payload.log_date or date.today(),
        amount_ml=payload.amount_ml,
    )
    db.add(entry)
    db.commit()
    total = sum(
        h.amount_ml for h in db.query(HydrationLog).filter(
            HydrationLog.user_id == current_user.id, HydrationLog.log_date == entry.log_date
        ).all()
    )
    return {"id": entry.id, "amount_ml": entry.amount_ml, "today_total_ml": total}


@router.get("/habits")
def list_habits(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    habits = db.query(Habit).filter(Habit.user_id == current_user.id).order_by(Habit.created_at).all()
    return [
        {
            "id": h.id,
            "title": h.title,
            "category": h.category,
            "target_days_per_week": h.target_days_per_week,
            "reminder_time": h.reminder_time,
            "is_active": h.is_active,
            "completed_today": db.query(HabitLog).filter(
                HabitLog.habit_id == h.id, HabitLog.log_date == today, HabitLog.completed == True  # noqa: E712
            ).first() is not None,
        }
        for h in habits
    ]


@router.post("/habits", status_code=201)
def create_habit(payload: HabitCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    h = Habit(
        user_id=current_user.id, title=payload.title.strip(), category=payload.category,
        target_days_per_week=payload.target_days_per_week, reminder_time=payload.reminder_time,
    )
    db.add(h)
    db.commit()
    db.refresh(h)
    return {"id": h.id, "title": h.title, "category": h.category}


@router.post("/habits/{habit_id}/toggle")
def toggle_habit(habit_id: str, payload: HabitToggleRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    h = db.query(Habit).filter(Habit.id == habit_id, Habit.user_id == current_user.id).first()
    if not h:
        raise HTTPException(status_code=404, detail="Habit not found.")
    ld = payload.log_date or date.today()
    existing = db.query(HabitLog).filter(HabitLog.habit_id == h.id, HabitLog.log_date == ld).first()
    if existing:
        existing.completed = payload.completed
    else:
        db.add(HabitLog(habit_id=h.id, user_id=current_user.id, log_date=ld, completed=payload.completed))
    db.commit()
    return {"habit_id": h.id, "log_date": str(ld), "completed": payload.completed}


@router.delete("/habits/{habit_id}")
def delete_habit(habit_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    h = db.query(Habit).filter(Habit.id == habit_id, Habit.user_id == current_user.id).first()
    if not h:
        raise HTTPException(status_code=404, detail="Habit not found.")
    db.delete(h)
    db.commit()
    return {"message": "Habit removed."}


@router.get("/goals")
def list_goals(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    goals = db.query(WellnessGoal).filter(WellnessGoal.user_id == current_user.id).order_by(WellnessGoal.created_at.desc()).all()
    return [
        {
            "id": g.id, "title": g.title, "category": g.category, "horizon": g.horizon,
            "description": g.description, "target_date": str(g.target_date) if g.target_date else None,
            "progress_percent": g.progress_percent, "milestones_json": g.milestones_json, "status": g.status,
        }
        for g in goals
    ]


@router.post("/goals", status_code=201)
def create_goal(payload: GoalCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    g = WellnessGoal(
        user_id=current_user.id, title=payload.title.strip(), category=payload.category,
        horizon=payload.horizon, description=payload.description, target_date=payload.target_date,
        milestones_json=payload.milestones_json,
    )
    db.add(g)
    db.commit()
    db.refresh(g)
    return {"id": g.id, "title": g.title, "category": g.category, "status": g.status}


@router.patch("/goals/{goal_id}")
def update_goal(goal_id: str, payload: GoalUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    g = db.query(WellnessGoal).filter(WellnessGoal.id == goal_id, WellnessGoal.user_id == current_user.id).first()
    if not g:
        raise HTTPException(status_code=404, detail="Goal not found.")
    if payload.progress_percent is not None:
        g.progress_percent = payload.progress_percent
    if payload.status is not None:
        g.status = payload.status
    if payload.milestones_json is not None:
        g.milestones_json = payload.milestones_json
        if len(payload.milestones_json) > 0:
            done = sum(1 for m in payload.milestones_json if m.get("done"))
            g.progress_percent = round((done / len(payload.milestones_json)) * 100)
    db.commit()
    return {"id": g.id, "progress_percent": g.progress_percent, "status": g.status}


@router.delete("/goals/{goal_id}")
def delete_goal(goal_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    g = db.query(WellnessGoal).filter(WellnessGoal.id == goal_id, WellnessGoal.user_id == current_user.id).first()
    if not g:
        raise HTTPException(status_code=404, detail="Goal not found.")
    db.delete(g)
    db.commit()
    return {"message": "Goal deleted."}


@router.get("/notifications")
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(30).all()
    pref = db.query(ReminderPreference).filter(ReminderPreference.user_id == current_user.id).first()
    return {
        "notifications": [
            {"id": n.id, "title": n.title, "message": n.message, "category": n.category, "is_read": n.is_read, "created_at": n.created_at.isoformat()}
            for n in items
        ],
        "preferences": {
            "in_app_enabled": pref.in_app_enabled if pref else True,
            "email_opt_in": pref.email_opt_in if pref else False,
            "push_opt_in": pref.push_opt_in if pref else False,
            "quiet_hours_start": pref.quiet_hours_start if pref else "22:00",
            "quiet_hours_end": pref.quiet_hours_end if pref else "06:30",
            "timezone": pref.timezone if pref else "Asia/Kolkata",
        },
    }


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(notification_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == notification_id, Notification.user_id == current_user.id).first()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found.")
    n.is_read = True
    db.commit()
    return {"message": "Marked as read."}


@router.put("/notifications/preferences")
def update_reminder_preferences(payload: ReminderPrefUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = db.query(ReminderPreference).filter(ReminderPreference.user_id == current_user.id).first()
    if not pref:
        pref = ReminderPreference(user_id=current_user.id)
        db.add(pref)
    for k in ("in_app_enabled", "email_opt_in", "push_opt_in", "quiet_hours_start", "quiet_hours_end", "timezone"):
        v = getattr(payload, k)
        if v is not None:
            setattr(pref, k, v)
    db.commit()
    return {"message": "Reminder preferences updated."}


@router.get("/analytics/overview")
def get_analytics_overview(
    days: int = Query(default=14, ge=7, le=90),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    since_date = date.today() - timedelta(days=days - 1)
    since_dt = datetime.now(timezone.utc) - timedelta(days=days)

    sleep = db.query(SleepLog).filter(SleepLog.user_id == current_user.id, SleepLog.log_date >= since_date).order_by(SleepLog.log_date).all()
    hydration = db.query(HydrationLog).filter(HydrationLog.user_id == current_user.id, HydrationLog.log_date >= since_date).all()
    moods = db.query(MoodLog).filter(MoodLog.user_id == current_user.id, MoodLog.logged_at >= since_dt).order_by(MoodLog.logged_at).all()
    workouts = db.query(WorkoutLog).filter(WorkoutLog.user_id == current_user.id, WorkoutLog.logged_at >= since_dt).all()
    weights = db.query(HealthMeasurement).filter(
        HealthMeasurement.user_id == current_user.id,
        HealthMeasurement.measurement_type == "weight",
        HealthMeasurement.measured_at >= since_dt,
    ).order_by(HealthMeasurement.measured_at).all()
    assessments = (
        db.query(AssessmentResponse, AssessmentResult)
        .join(AssessmentResult, AssessmentResult.response_id == AssessmentResponse.id)
        .filter(AssessmentResponse.user_id == current_user.id)
        .order_by(AssessmentResponse.submitted_at.desc())
        .limit(10)
        .all()
    )

    hydration_by_day: dict[str, int] = {}
    for h in hydration:
        key = str(h.log_date)
        hydration_by_day[key] = hydration_by_day.get(key, 0) + h.amount_ml

    return {
        "range_days": days,
        "transparency_note": "Charts show only values you logged. Missing days are omitted rather than interpolated, and trends do not imply clinical causation.",
        "sleep_series": [{"date": str(s.log_date), "hours": s.duration_hours, "quality": s.quality_rating} for s in sleep],
        "hydration_series": [{"date": k, "amount_ml": v} for k, v in sorted(hydration_by_day.items())],
        "mood_series": [
            {"date": m.logged_at.date().isoformat(), "mood_score": m.mood_score, "energy": m.energy_level, "stress": m.stress_level, "label": m.mood_label}
            for m in moods
        ],
        "weight_series": [{"date": w.measured_at.date().isoformat(), "weight_kg": w.value_primary} for w in weights],
        "workout_summary": {
            "sessions_count": len(workouts),
            "total_minutes": sum(w.duration_minutes for w in workouts),
        },
        "assessment_history": [
            {
                "id": resp.id,
                "submitted_at": resp.submitted_at.isoformat() if resp.submitted_at else None,
                "score": res.score,
                "max_score": res.max_score,
                "band_label": res.band_label,
            }
            for resp, res in assessments
        ],
        "averages": {
            "avg_sleep_hours": round(sum(s.duration_hours for s in sleep) / len(sleep), 1) if sleep else None,
            "avg_hydration_ml": round(sum(hydration_by_day.values()) / len(hydration_by_day)) if hydration_by_day else None,
            "avg_mood_score": round(sum(m.mood_score for m in moods) / len(moods), 1) if moods else None,
        },
    }

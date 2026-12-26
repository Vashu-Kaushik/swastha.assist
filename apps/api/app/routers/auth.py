from __future__ import annotations

import secrets
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Request, Response, UploadFile, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_auth
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    hash_token,
    record_audit_log,
    verify_password,
)
from app.models.entities import (
    Allergy,
    AssessmentResponse,
    ConsentRecord,
    HealthJournalEntry,
    HealthMeasurement,
    HealthProfile,
    HydrationLog,
    MedicalCondition,
    MedicalDocument,
    Medication,
    MoodLog,
    Notification,
    ReflectionEntry,
    ReminderPreference,
    Routine,
    RoutineActivity,
    SleepLog,
    User,
    UserPreference,
    UserProfile,
    WellnessGoal,
    WorkoutLog,
)
from app.ai.service import _call_gemini
from app.core.config import get_settings
from app.services.wellness_engine import (
    ROUTINE_TEMPLATES,
    calculate_duration_minutes,
    generate_initial_plan_summary,
    shift_template_activities,
)

router = APIRouter(tags=["Authentication & Profile"])
settings = get_settings()


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class PasswordResetRequestBody(BaseModel):
    email: EmailStr


class PasswordResetConfirmBody(BaseModel):
    email: EmailStr
    reset_token: str
    new_password: str = Field(min_length=8, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    date_of_birth: Optional[date] = None
    age_years: Optional[int] = Field(default=None, ge=5, le=120)
    gender: Optional[str] = None
    religion: Optional[str] = None
    region: Optional[str] = None
    profession: Optional[str] = None
    work_status: Optional[str] = None
    work_hours_per_day: Optional[float] = Field(default=None, ge=0, le=24)
    shift_work: Optional[bool] = None
    wake_time: Optional[str] = None
    bedtime: Optional[str] = None
    activity_level: Optional[str] = None
    fitness_experience: Optional[str] = None
    dietary_preference: Optional[str] = None
    regional_cuisine: Optional[str] = None
    cooking_availability: Optional[str] = None
    food_budget: Optional[str] = None
    monthly_food_budget_inr: Optional[int] = Field(default=None, ge=500, le=200000)
    physical_limitations: Optional[str] = None
    guardian_consent_confirmed: Optional[bool] = None
    guardian_name: Optional[str] = None
    wellness_goals_json: Optional[List[str]] = None
    bio: Optional[str] = Field(default=None, max_length=600)
    language: Optional[str] = None
    timezone: Optional[str] = None
    senior_mode: Optional[bool] = None
    reduced_motion: Optional[bool] = None
    ai_context_consent: Optional[bool] = None
    spiritual_content_enabled: Optional[bool] = None
    daily_hydration_goal_ml: Optional[int] = Field(default=None, ge=500, le=6000)


class OnboardingRequest(ProfileUpdateRequest):
    height_cm: Optional[float] = Field(default=None, ge=50, le=250)
    weight_kg: Optional[float] = Field(default=None, ge=15, le=300)
    blood_group: Optional[str] = None
    allergies: List[str] = Field(default_factory=list)
    existing_conditions: List[str] = Field(default_factory=list)
    medications: List[str] = Field(default_factory=list)
    no_known_allergies: bool = False
    no_existing_conditions: bool = False
    no_current_medications: bool = False
    dietary_restrictions: Optional[str] = None
    strict_validation: bool = False
    create_starter_routine: bool = True


def _serialize_user(db: Session, user: User) -> dict:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    prefs = db.query(UserPreference).filter(UserPreference.user_id == user.id).first()
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == user.id).first()
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "is_verified": user.is_verified,
        "is_demo": user.is_demo,
        "onboarding_completed": user.onboarding_completed,
        "profile": {
            "date_of_birth": str(profile.date_of_birth) if profile and profile.date_of_birth else None,
            "age_years": profile.age_years if profile else None,
            "gender": profile.gender if profile else None,
            "religion": profile.religion if profile else None,
            "region": profile.region if profile else None,
            "profession": profile.profession if profile else None,
            "work_status": profile.work_status if profile else None,
            "work_hours_per_day": profile.work_hours_per_day if profile else None,
            "shift_work": profile.shift_work if profile else False,
            "wake_time": profile.wake_time if profile else None,
            "bedtime": profile.bedtime if profile else None,
            "activity_level": profile.activity_level if profile else None,
            "fitness_experience": profile.fitness_experience if profile else "beginner",
            "dietary_preference": profile.dietary_preference if profile else None,
            "regional_cuisine": profile.regional_cuisine if profile else None,
            "cooking_availability": profile.cooking_availability if profile else None,
            "food_budget": profile.food_budget if profile else None,
            "monthly_food_budget_inr": profile.monthly_food_budget_inr if profile else None,
            "blood_group": hp.blood_group if hp else None,
            "physical_limitations": profile.physical_limitations if profile else None,
            "is_minor": profile.is_minor if profile else False,
            "guardian_consent_confirmed": profile.guardian_consent_confirmed if profile else False,
            "guardian_name": profile.guardian_name if profile else None,
            "wellness_goals_json": profile.wellness_goals_json if profile else [],
            "bio": profile.bio if profile else None,
            "avatar_url": (
                f"/profile/avatar/view?v={int(profile.updated_at.timestamp())}"
                if profile and profile.avatar_storage_key
                else None
            ),
            "height_cm": hp.height_cm if hp else None,
            "weight_kg": hp.weight_kg if hp else None,
        },
        "preferences": {
            "language": prefs.language if prefs else "en",
            "timezone": prefs.timezone if prefs else "Asia/Kolkata",
            "senior_mode": prefs.senior_mode if prefs else False,
            "reduced_motion": prefs.reduced_motion if prefs else False,
            "ai_context_consent": prefs.ai_context_consent if prefs else False,
            "spiritual_content_enabled": prefs.spiritual_content_enabled if prefs else True,
            "daily_hydration_goal_ml": prefs.daily_hydration_goal_ml if prefs else 2200,
        },
    }


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )


@router.post("/auth/register", status_code=status.HTTP_201_CREATED, dependencies=[Depends(rate_limit_auth)])
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists. Please sign in instead.",
        )

    raw_verify_token = secrets.token_urlsafe(24)
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role="user",
        is_verified=False,
        is_demo=False,
        verification_token_hash=hash_token(raw_verify_token),
        onboarding_completed=False,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id))
    db.add(UserPreference(user_id=user.id))
    db.add(ReminderPreference(user_id=user.id))
    db.add(Notification(
        user_id=user.id,
        title="Welcome to Swastha Assist",
        message="Complete your quick setup to personalize your daily routine, nutrition, and wellness workspace.",
        category="system",
    ))
    db.commit()

    token = create_access_token(user.id, user.email, user.role)
    _set_session_cookie(response, token)
    record_audit_log(
        db,
        user_id=user.id,
        action="auth.register",
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(db, user),
        "email_verification_note": (
            "SMTP email delivery is not configured in this environment. "
            "Use the verification token returned here to test verification."
            if not settings.smtp_configured
            else "Verification email dispatched."
        ),
        "dev_verification_token": raw_verify_token if not settings.smtp_configured else None,
    }


@router.post("/auth/login", dependencies=[Depends(rate_limit_auth)])
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email, User.is_active == True).first()  # noqa: E712
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(user.id, user.email, user.role)
    _set_session_cookie(response, token)
    record_audit_log(
        db,
        user_id=user.id,
        action="auth.login",
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(db, user)}


@router.post("/auth/logout")
def logout(response: Response):
    response.delete_cookie(settings.AUTH_COOKIE_NAME, path="/")
    return {"message": "Signed out successfully."}


@router.get("/auth/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _serialize_user(db, current_user)


@router.post("/auth/verify-email")
def verify_email(token: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.is_verified:
        return {"message": "Email is already verified."}
    if not current_user.verification_token_hash or current_user.verification_token_hash != hash_token(token):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification token.")
    current_user.is_verified = True
    current_user.verification_token_hash = None
    db.commit()
    return {"message": "Email verified successfully."}


@router.post("/auth/password-reset/request", dependencies=[Depends(rate_limit_auth)])
def request_password_reset(payload: PasswordResetRequestBody, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not user:
        return {"message": "If an account exists for this email, reset instructions have been prepared."}
    raw_tok = secrets.token_urlsafe(24)
    user.reset_token_hash = hash_token(raw_tok)
    user.reset_token_expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
    db.commit()
    return {
        "message": (
            "If an account exists for this email, reset instructions have been prepared."
            if settings.smtp_configured
            else "SMTP is unconfigured in local mode; a reset token is returned below for testing."
        ),
        "dev_reset_token": raw_tok if not settings.smtp_configured else None,
    }


@router.post("/auth/password-reset/confirm", dependencies=[Depends(rate_limit_auth)])
def confirm_password_reset(payload: PasswordResetConfirmBody, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not user or not user.reset_token_hash or not user.reset_token_expires_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token.")
    exp = user.reset_token_expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > exp or user.reset_token_hash != hash_token(payload.reset_token):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token.")
    user.password_hash = hash_password(payload.new_password)
    user.reset_token_hash = None
    user.reset_token_expires_at = None
    db.commit()
    return {"message": "Password updated successfully. You may now sign in."}


@router.get("/profile")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _serialize_user(db, current_user)


@router.post("/profile/avatar")
def upload_profile_avatar(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.services.storage import delete_private_file, validate_and_save_avatar

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    storage_key, mime_type = validate_and_save_avatar(file)
    old_key = profile.avatar_storage_key
    profile.avatar_storage_key = storage_key
    profile.avatar_mime_type = mime_type
    db.commit()
    db.refresh(profile)

    if old_key:
        delete_private_file(old_key)

    record_audit_log(
        db,
        user_id=current_user.id,
        action="profile.avatar_updated",
        resource_type="user_profile",
        resource_id=profile.id,
        ip_address=request.client.host if request.client else None,
    )
    return _serialize_user(db, current_user)


@router.get("/profile/avatar/view")
def view_profile_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.services.storage import read_private_file

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile or not profile.avatar_storage_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No profile photo uploaded.")
    raw = read_private_file(profile.avatar_storage_key)
    return Response(
        content=raw,
        media_type=profile.avatar_mime_type or "image/png",
        headers={"Cache-Control": "private, max-age=3600"},
    )


@router.delete("/profile/avatar")
def delete_profile_avatar(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.services.storage import delete_private_file

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if profile and profile.avatar_storage_key:
        delete_private_file(profile.avatar_storage_key)
        profile.avatar_storage_key = None
        profile.avatar_mime_type = None
        db.commit()
        record_audit_log(
            db,
            user_id=current_user.id,
            action="profile.avatar_removed",
            resource_type="user_profile",
            resource_id=profile.id,
            ip_address=request.client.host if request.client else None,
        )
    return _serialize_user(db, current_user)


@router.put("/profile")
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()

    for field in (
        "date_of_birth", "age_years", "gender", "religion", "region", "profession", "work_status",
        "work_hours_per_day", "shift_work", "wake_time", "bedtime", "activity_level",
        "fitness_experience", "dietary_preference", "regional_cuisine", "cooking_availability",
        "food_budget", "monthly_food_budget_inr", "physical_limitations", "guardian_consent_confirmed",
        "guardian_name", "wellness_goals_json", "bio",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    if profile.age_years is not None:
        profile.is_minor = profile.age_years < 18

    for field in (
        "language", "timezone", "senior_mode", "reduced_motion",
        "ai_context_consent", "spiritual_content_enabled", "daily_hydration_goal_ml",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(prefs, field, val)

    db.commit()
    return _serialize_user(db, current_user)


@router.post("/onboarding/complete")
async def complete_onboarding(
    payload: OnboardingRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)

    age_val = payload.age_years
    if age_val is None and payload.date_of_birth:
        today = date.today()
        age_val = today.year - payload.date_of_birth.year - (
            (today.month, today.day) < (payload.date_of_birth.month, payload.date_of_birth.day)
        )

    # Strict server-side mandatory validation when initiated from the full onboarding wizard
    if payload.strict_validation:
        missing = []
        if not (payload.full_name or "").strip():
            missing.append("Full name")
        if age_val is None:
            missing.append("Age")
        if not (payload.language or "").strip():
            missing.append("Preferred language")
        if not (payload.gender or "").strip():
            missing.append("Gender")
        if not (payload.blood_group or "").strip():
            missing.append("Blood group")
        if not (payload.religion or "").strip():
            missing.append("Religion / Cultural background")
        if not (payload.region or "").strip():
            missing.append("State / UT")
        if not (payload.work_status or "").strip():
            missing.append("Status")
        if not (payload.wake_time or "").strip():
            missing.append("Typical wake-up time")
        if not (payload.bedtime or "").strip():
            missing.append("Typical bedtime")
        if not (payload.activity_level or "").strip():
            missing.append("Activity level")
        if not (payload.fitness_experience or "").strip():
            missing.append("Fitness experience")
        if not payload.height_cm:
            missing.append("Height (cm)")
        if not payload.weight_kg:
            missing.append("Weight (kg)")
        if not payload.no_known_allergies and not [a for a in payload.allergies if a.strip()]:
            missing.append("Allergies (or select 'No known allergies')")
        if not payload.no_existing_conditions and not [c for c in payload.existing_conditions if c.strip()]:
            missing.append("Existing conditions (or select 'None')")
        if not payload.no_current_medications and not [m for m in payload.medications if m.strip()]:
            missing.append("Current medications (or select 'None')")
        if not (payload.dietary_preference or "").strip():
            missing.append("Dietary preference")
        if not (payload.regional_cuisine or "").strip():
            missing.append("Regional cuisine")
        if not (payload.cooking_availability or "").strip():
            missing.append("Cooking time available")
        if not (payload.food_budget or "").strip():
            missing.append("Typical grocery budget")
        if not payload.wellness_goals_json:
            missing.append("At least one wellness focus")
        if missing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please complete all required fields: " + ", ".join(missing),
            )

    is_minor = (age_val is not None and age_val < 18)
    if is_minor and (payload.allergies or payload.existing_conditions or payload.medications or payload.height_cm or payload.weight_kg):
        if not payload.guardian_consent_confirmed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Guardian consent confirmation is required before storing sensitive health details for minors under 18.",
            )

    if payload.full_name:
        current_user.full_name = payload.full_name.strip()

    for field in (
        "date_of_birth", "gender", "religion", "region", "profession", "work_status",
        "work_hours_per_day", "shift_work", "wake_time", "bedtime", "activity_level",
        "fitness_experience", "dietary_preference", "regional_cuisine", "cooking_availability",
        "food_budget", "monthly_food_budget_inr", "physical_limitations", "guardian_consent_confirmed",
        "guardian_name", "wellness_goals_json", "bio",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    profile.age_years = age_val
    profile.is_minor = is_minor

    if payload.language:
        prefs.language = payload.language
    if payload.ai_context_consent is not None:
        prefs.ai_context_consent = payload.ai_context_consent

    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    if payload.height_cm or payload.weight_kg or payload.blood_group:
        if not hp:
            hp = HealthProfile(user_id=current_user.id)
            db.add(hp)
        if payload.height_cm:
            hp.height_cm = payload.height_cm
        if payload.weight_kg:
            hp.weight_kg = payload.weight_kg
        if payload.blood_group:
            hp.blood_group = payload.blood_group.strip()

    clean_allergies = [] if payload.no_known_allergies else [a.strip() for a in payload.allergies if a.strip()]
    clean_conditions = [] if payload.no_existing_conditions else [c.strip() for c in payload.existing_conditions if c.strip()]
    clean_medications = [] if payload.no_current_medications else [m.strip() for m in payload.medications if m.strip()]

    for a in clean_allergies:
        db.add(Allergy(user_id=current_user.id, allergen=a))
    for c in clean_conditions:
        db.add(MedicalCondition(user_id=current_user.id, condition_name=c))
    for m in clean_medications:
        db.add(Medication(user_id=current_user.id, name=m))

    if is_minor and payload.guardian_consent_confirmed:
        db.add(ConsentRecord(
            user_id=current_user.id,
            consent_type="minor_guardian_consent",
            granted=True,
            notes=f"Guardian: {payload.guardian_name or 'Confirmed via onboarding'}",
        ))

    # Generate starter routine DYNAMICALLY shifted to the user's real wake_time!
    if payload.create_starter_routine and db.query(Routine).filter(Routine.user_id == current_user.id).count() == 0:
        if profile.shift_work:
            tkey = "night_shift"
        elif is_minor:
            tkey = "school_student"
        elif age_val and age_val >= 60:
            tkey = "senior_citizen"
        elif profile.work_status == "student":
            tkey = "university_student"
        elif profile.work_status == "homemaker":
            tkey = "homemaker"
        elif profile.work_status == "remote":
            tkey = "remote_worker"
        else:
            tkey = "office_professional"
        tmpl = ROUTINE_TEMPLATES[tkey]
        acts = shift_template_activities(tmpl["activities"], profile.wake_time if not profile.shift_work else None)
        r = Routine(user_id=current_user.id, name=f"My {tmpl['label']} Routine", template_type=tkey, is_active=True)
        db.add(r)
        db.flush()
        for idx, (title, cat, st, en) in enumerate(acts):
            db.add(RoutineActivity(
                routine_id=r.id, user_id=current_user.id, title=title, category=cat,
                start_time=st, end_time=en, duration_minutes=calculate_duration_minutes(st, en),
                sort_order=idx,
            ))

    plan_summary = generate_initial_plan_summary(
        profile,
        blood_group=payload.blood_group,
        allergies=clean_allergies,
        conditions=clean_conditions,
        medications=clean_medications,
        height_cm=payload.height_cm or (hp.height_cm if hp else None),
        weight_kg=payload.weight_kg or (hp.weight_kg if hp else None),
    )

    # Optionally analyze onboarding data with Gemini AI and store crisp non-clinical note on Health Card
    ai_analysis = None
    settings_now = get_settings()
    if settings_now.AI_PROVIDER in ("auto", "gemini") and settings_now.gemini_configured:
        try:
            prompt = (
                f"Analyze this Swastha Assist user's onboarding wellness profile (non-clinical lifestyle planning ONLY; "
                f"never diagnose, never prescribe, never give weight-loss deficits for minors):\n"
                f"- Name: {current_user.full_name}, Age: {age_val}, Minor: {is_minor}, Gender: {profile.gender}, State: {profile.region}\n"
                f"- Blood group: {payload.blood_group or 'Not specified'}, Status: {profile.work_status}, Profession: {profile.profession or 'Not specified'}\n"
                f"- Wake: {profile.wake_time}, Bedtime: {profile.bedtime}, Activity: {profile.activity_level}, Fitness: {profile.fitness_experience}\n"
                f"- Height: {payload.height_cm} cm, Weight: {payload.weight_kg} kg\n"
                f"- Allergies: {clean_allergies or 'None reported'}, Conditions: {clean_conditions or 'None reported'}, Medications: {clean_medications or 'None reported'}\n"
                f"- Diet: {profile.dietary_preference}, Regional cuisine: {profile.regional_cuisine}, Cooking time: {profile.cooking_availability}\n"
                f"- Estimated grocery budget: Rs {plan_summary['food_expenditure']['monthly_inr']}/month\n"
                f"- Focus goals: {profile.wellness_goals_json}\n\n"
                f"Write a warm, clear, practical 4-bullet starter analysis covering (1) Routine & Sleep, "
                f"(2) Regional Diet & Budget, (3) Safe Movement, and (4) Health Card summary reminder. Max 130 words, no markdown headers."
            )
            ai_analysis = (await _call_gemini(prompt, [], "Onboarding Profile Analysis")).strip()
            plan_summary["ai_analysis"] = ai_analysis
            if hp:
                hp.relevant_history = (
                    f"User-entered onboarding profile summary (NOT clinically verified; reviewed {date.today()}):\n"
                    f"State: {profile.region or '—'} · Blood Group: {hp.blood_group or '—'} · "
                    f"Diet: {profile.dietary_preference or '—'} ({profile.regional_cuisine or '—'}) · "
                    f"Allergies: {', '.join(clean_allergies) if clean_allergies else 'None reported'} · "
                    f"Conditions: {', '.join(clean_conditions) if clean_conditions else 'None reported'} · "
                    f"Medications: {', '.join(clean_medications) if clean_medications else 'None reported'}."
                )
        except Exception:
            plan_summary["ai_analysis"] = None

    if not ai_analysis and hp and not hp.relevant_history:
        hp.relevant_history = (
            f"User-entered onboarding profile summary (NOT clinically verified; saved {date.today()}): "
            f"State: {profile.region or '—'} · Blood Group: {hp.blood_group or '—'} · "
            f"Diet: {profile.dietary_preference or '—'} ({profile.regional_cuisine or '—'}) · "
            f"Allergies: {', '.join(clean_allergies) if clean_allergies else 'None reported'}."
        )

    current_user.onboarding_completed = True
    db.commit()
    record_audit_log(
        db, user_id=current_user.id, action="onboarding.complete",
        resource_type="user", resource_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {
        "user": _serialize_user(db, current_user),
        "plan_summary": plan_summary,
    }


@router.get("/auth/export-data")
def export_account_data(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Export all user-owned records as structured JSON."""
    record_audit_log(
        db, user_id=current_user.id, action="account.export_data",
        resource_type="user", resource_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "account": _serialize_user(db, current_user),
        "goals": [{"title": g.title, "category": g.category, "status": g.status, "progress_percent": g.progress_percent} for g in db.query(WellnessGoal).filter(WellnessGoal.user_id == current_user.id).all()],
        "sleep_logs": [{"date": str(s.log_date), "duration_hours": s.duration_hours, "quality": s.quality_rating} for s in db.query(SleepLog).filter(SleepLog.user_id == current_user.id).all()],
        "hydration_logs": [{"date": str(h.log_date), "amount_ml": h.amount_ml} for h in db.query(HydrationLog).filter(HydrationLog.user_id == current_user.id).all()],
        "mood_logs": [{"mood": m.mood_label, "score": m.mood_score, "energy": m.energy_level, "stress": m.stress_level, "logged_at": m.logged_at.isoformat()} for m in db.query(MoodLog).filter(MoodLog.user_id == current_user.id).all()],
        "reflections": [{"date": str(r.entry_date), "category": r.category, "title": r.title, "content": r.content} for r in db.query(ReflectionEntry).filter(ReflectionEntry.user_id == current_user.id).all()],
        "journal_entries": [{"date": str(j.entry_date), "title": j.title, "content": j.content, "tags": j.tags_json} for j in db.query(HealthJournalEntry).filter(HealthJournalEntry.user_id == current_user.id).all()],
        "health_measurements": [{"type": m.measurement_type, "value": m.value_primary, "secondary": m.value_secondary, "unit": m.unit, "source": m.source, "measured_at": m.measured_at.isoformat()} for m in db.query(HealthMeasurement).filter(HealthMeasurement.user_id == current_user.id).all()],
        "medical_documents_metadata": [{"title": d.title, "category": d.category, "filename": d.original_filename, "uploaded_at": d.created_at.isoformat()} for d in db.query(MedicalDocument).filter(MedicalDocument.user_id == current_user.id).all()],
        "assessments_submitted": db.query(AssessmentResponse).filter(AssessmentResponse.user_id == current_user.id, AssessmentResponse.status == "submitted").count(),
        "workouts_logged": db.query(WorkoutLog).filter(WorkoutLog.user_id == current_user.id).count(),
    }


@router.delete("/auth/account")
def delete_account(
    request: Request,
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.services.storage import delete_private_file

    docs = db.query(MedicalDocument).filter(MedicalDocument.user_id == current_user.id).all()
    for d in docs:
        delete_private_file(d.storage_key)

    uid = current_user.id
    record_audit_log(
        db, user_id=None, action="account.deleted",
        resource_type="user", resource_id=uid,
        ip_address=request.client.host if request.client else None,
    )
    db.delete(current_user)
    db.commit()
    response.delete_cookie(settings.AUTH_COOKIE_NAME, path="/")
    return {"message": "Your account and associated records have been permanently deleted."}

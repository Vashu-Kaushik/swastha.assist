from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def new_uuid() -> str:
    return str(uuid.uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


# ==============================================================================
# 1. IDENTITY, PROFILES, CONSENT & FAMILY
# ==============================================================================

class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(180), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="user", nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verification_token_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    reset_token_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    reset_token_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    profile: Mapped[Optional[UserProfile]] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    preferences: Mapped[Optional[UserPreference]] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    health_profile: Mapped[Optional[HealthProfile]] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserProfile(TimestampMixin, Base):
    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    date_of_birth: Mapped[Optional[datetime]] = mapped_column(Date, nullable=True)
    age_years: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    religion: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    profession: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    work_status: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    work_hours_per_day: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    shift_work: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    wake_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    bedtime: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    activity_level: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    fitness_experience: Mapped[Optional[str]] = mapped_column(String(30), default="beginner")
    dietary_preference: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    regional_cuisine: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    cooking_availability: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    food_budget: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    monthly_food_budget_inr: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    physical_limitations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_minor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    guardian_consent_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    guardian_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    wellness_goals_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    avatar_storage_key: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    avatar_mime_type: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)

    user: Mapped[User] = relationship(back_populates="profile")


class UserPreference(TimestampMixin, Base):
    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    senior_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reduced_motion: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ai_context_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    spiritual_content_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    daily_hydration_goal_ml: Mapped[int] = mapped_column(Integer, default=2200, nullable=False)

    user: Mapped[User] = relationship(back_populates="preferences")


class ConsentRecord(TimestampMixin, Base):
    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    consent_type: Mapped[str] = mapped_column(String(80), nullable=False)
    granted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    version: Mapped[str] = mapped_column(String(20), default="1.0", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class FamilyProfile(TimestampMixin, Base):
    __tablename__ = "family_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    member_name: Mapped[str] = mapped_column(String(160), nullable=False)
    relationship_label: Mapped[str] = mapped_column(String(60), nullable=False)
    member_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_dependent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    age_group: Mapped[str] = mapped_column(String(40), default="adult", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)


class CaregiverPermission(TimestampMixin, Base):
    __tablename__ = "caregiver_permissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    family_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("family_profiles.id", ondelete="CASCADE"), index=True
    )
    owner_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    scope: Mapped[str] = mapped_column(String(80), nullable=False)  # appointments | summary_vitals | emergency_info
    is_granted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


# ==============================================================================
# 2. GOALS, HABITS & ROUTINES
# ==============================================================================

class WellnessGoal(TimestampMixin, Base):
    __tablename__ = "wellness_goals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="routine", nullable=False)
    horizon: Mapped[str] = mapped_column(String(20), default="short_term", nullable=False)  # short_term | long_term
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    target_date: Mapped[Optional[datetime]] = mapped_column(Date, nullable=True)
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    milestones_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="active", nullable=False)


class Habit(TimestampMixin, Base):
    __tablename__ = "habits"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="routine", nullable=False)
    frequency: Mapped[str] = mapped_column(String(30), default="daily", nullable=False)
    target_days_per_week: Mapped[int] = mapped_column(Integer, default=7, nullable=False)
    reminder_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class HabitLog(TimestampMixin, Base):
    __tablename__ = "habit_logs"
    __table_args__ = (UniqueConstraint("habit_id", "log_date", name="uq_habit_log_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    habit_id: Mapped[str] = mapped_column(String(36), ForeignKey("habits.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Routine(TimestampMixin, Base):
    __tablename__ = "routines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    template_type: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    day_of_week: Mapped[str] = mapped_column(String(20), default="weekday", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    activities: Mapped[list[RoutineActivity]] = relationship(
        back_populates="routine", cascade="all, delete-orphan", order_by="RoutineActivity.start_time"
    )


class RoutineActivity(TimestampMixin, Base):
    __tablename__ = "routine_activities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    routine_id: Mapped[str] = mapped_column(String(36), ForeignKey("routines.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="routine", nullable=False)
    start_time: Mapped[str] = mapped_column(String(10), nullable=False)  # HH:MM
    end_time: Mapped[str] = mapped_column(String(10), nullable=False)    # HH:MM
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    is_recurring: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    routine: Mapped[Routine] = relationship(back_populates="activities")


class RoutineCompletionLog(TimestampMixin, Base):
    __tablename__ = "routine_completion_logs"
    __table_args__ = (UniqueConstraint("activity_id", "log_date", name="uq_routine_completion_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    activity_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("routine_activities.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


# ==============================================================================
# 3. NUTRITION, FOODS, RECIPES, MEAL PLANS & GROCERY LISTS
# ==============================================================================

class FoodItem(TimestampMixin, Base):
    __tablename__ = "food_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    hindi_name: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    region: Mapped[str] = mapped_column(String(80), default="Pan-India", nullable=False)
    dietary_tags_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    traditional_guna: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)  # satvik | rajsik | tamsik
    serving_label: Mapped[str] = mapped_column(String(80), default="100 g", nullable=False)
    serving_grams: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    approx_cost_inr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    allergens_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    source_reference: Mapped[str] = mapped_column(
        String(220), default="Reference estimate based on ICMR-NIN IFCT 2017 (pending formal table verification)", nullable=False
    )

    nutrients: Mapped[Optional[FoodNutrient]] = relationship(back_populates="food", uselist=False, cascade="all, delete-orphan")


class FoodNutrient(TimestampMixin, Base):
    __tablename__ = "food_nutrients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    food_id: Mapped[str] = mapped_column(String(36), ForeignKey("food_items.id", ondelete="CASCADE"), unique=True)
    energy_kcal: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    protein_g: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    carbs_g: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fat_g: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fiber_g: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    iron_mg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    calcium_mg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    food: Mapped[FoodItem] = relationship(back_populates="nutrients")


class Recipe(TimestampMixin, Base):
    __tablename__ = "recipes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    meal_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    dietary_type: Mapped[str] = mapped_column(String(40), default="vegetarian", nullable=False)
    traditional_guna: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    region: Mapped[str] = mapped_column(String(80), default="Pan-India", nullable=False)
    prep_minutes: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    servings: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    portion_description: Mapped[str] = mapped_column(String(140), nullable=False)
    approx_cost_inr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    energy_kcal_per_serving: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    protein_g_per_serving: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    carbs_g_per_serving: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fat_g_per_serving: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    allergens_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    instructions_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    cooking_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    created_by_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    nutrition_source: Mapped[str] = mapped_column(
        String(220), default="Approximate sum of household Indian ingredients (IFCT 2017 reference)", nullable=False
    )

    ingredients: Mapped[list[RecipeIngredient]] = relationship(back_populates="recipe", cascade="all, delete-orphan")


class RecipeIngredient(TimestampMixin, Base):
    __tablename__ = "recipe_ingredients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    recipe_id: Mapped[str] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="CASCADE"), index=True)
    food_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("food_items.id", ondelete="SET NULL"), nullable=True)
    ingredient_name: Mapped[str] = mapped_column(String(160), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    unit: Mapped[str] = mapped_column(String(40), default="cup", nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="pantry", nullable=False)

    recipe: Mapped[Recipe] = relationship(back_populates="ingredients")


class MealPlan(TimestampMixin, Base):
    __tablename__ = "meal_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    week_start_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    dietary_preference: Mapped[str] = mapped_column(String(40), default="vegetarian", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    items: Mapped[list[MealPlanItem]] = relationship(back_populates="meal_plan", cascade="all, delete-orphan")


class MealPlanItem(TimestampMixin, Base):
    __tablename__ = "meal_plan_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    meal_plan_id: Mapped[str] = mapped_column(String(36), ForeignKey("meal_plans.id", ondelete="CASCADE"), index=True)
    day_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0=Mon .. 6=Sun
    meal_slot: Mapped[str] = mapped_column(String(40), nullable=False)
    recipe_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)
    custom_meal_name: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    servings: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    meal_plan: Mapped[MealPlan] = relationship(back_populates="items")
    recipe: Mapped[Optional[Recipe]] = relationship()


class GroceryList(TimestampMixin, Base):
    __tablename__ = "grocery_lists"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    meal_plan_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("meal_plans.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)

    items: Mapped[list[GroceryListItem]] = relationship(back_populates="grocery_list", cascade="all, delete-orphan")


class GroceryListItem(TimestampMixin, Base):
    __tablename__ = "grocery_list_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    grocery_list_id: Mapped[str] = mapped_column(String(36), ForeignKey("grocery_lists.id", ondelete="CASCADE"), index=True)
    item_name: Mapped[str] = mapped_column(String(180), nullable=False)
    quantity_label: Mapped[str] = mapped_column(String(80), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="produce", nullable=False)
    checked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    grocery_list: Mapped[GroceryList] = relationship(back_populates="items")


class FoodLog(TimestampMixin, Base):
    """Persistent Daily Food & Macro Diary entry (inspired by MyFitnessPal / HealthifyMe)."""
    __tablename__ = "food_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    meal_slot: Mapped[str] = mapped_column(String(40), nullable=False)  # breakfast | mid_morning | lunch | evening_snack | dinner
    item_name: Mapped[str] = mapped_column(String(200), nullable=False)
    serving_label: Mapped[str] = mapped_column(String(100), default="1 serving", nullable=False)
    servings: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    energy_kcal: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    protein_g: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    carbs_g: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    fat_g: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    fiber_g: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    food_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("food_items.id", ondelete="SET NULL"), nullable=True)
    recipe_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)


# ==============================================================================
# 4. PHYSICAL FITNESS & YOGA ACADEMY
# ==============================================================================

class WorkoutProgram(TimestampMixin, Base):
    __tablename__ = "workout_programs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    level: Mapped[str] = mapped_column(String(30), nullable=False, index=True)  # beginner | intermediate | advanced
    duration_minutes: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    equipment_needed: Mapped[str] = mapped_column(String(120), default="None", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    safety_notes: Mapped[str] = mapped_column(Text, nullable=False)

    sessions: Mapped[list[WorkoutSession]] = relationship(back_populates="program", cascade="all, delete-orphan")


class WorkoutSession(TimestampMixin, Base):
    __tablename__ = "workout_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    program_id: Mapped[str] = mapped_column(String(36), ForeignKey("workout_programs.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    day_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=20, nullable=False)

    program: Mapped[WorkoutProgram] = relationship(back_populates="sessions")
    exercises: Mapped[list[Exercise]] = relationship(back_populates="session", cascade="all, delete-orphan", order_by="Exercise.sort_order")


class Exercise(TimestampMixin, Base):
    __tablename__ = "exercises"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("workout_sessions.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    sets: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    reps_or_duration: Mapped[str] = mapped_column(String(60), default="10 reps", nullable=False)
    rest_seconds: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    alternative: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    safety_precaution: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    session: Mapped[WorkoutSession] = relationship(back_populates="exercises")


class WorkoutLog(TimestampMixin, Base):
    __tablename__ = "workout_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    program_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("workout_programs.id", ondelete="SET NULL"), nullable=True)
    session_title: Mapped[str] = mapped_column(String(180), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    perceived_effort: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class YogaCourse(TimestampMixin, Base):
    __tablename__ = "yoga_courses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    level: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    total_days: Mapped[int] = mapped_column(Integer, default=7, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    safety_notice: Mapped[str] = mapped_column(Text, nullable=False)

    lessons: Mapped[list[YogaLesson]] = relationship(back_populates="course", cascade="all, delete-orphan", order_by="YogaLesson.day_number")


class YogaLesson(TimestampMixin, Base):
    __tablename__ = "yoga_lessons"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("yoga_courses.id", ondelete="CASCADE"), index=True)
    day_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    asana_name: Mapped[str] = mapped_column(String(180), nullable=False)
    sanskrit_name: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    difficulty: Mapped[str] = mapped_column(String(30), default="beginner", nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    instructions_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    safety_precautions: Mapped[str] = mapped_column(Text, nullable=False)
    contraindications: Mapped[str] = mapped_column(Text, nullable=False)

    course: Mapped[YogaCourse] = relationship(back_populates="lessons")


class LessonProgress(TimestampMixin, Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson_progress"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("yoga_courses.id", ondelete="CASCADE"), index=True)
    lesson_id: Mapped[str] = mapped_column(String(36), ForeignKey("yoga_lessons.id", ondelete="CASCADE"), index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    saved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), default=utcnow)


# ==============================================================================
# 5. MENTAL WELLNESS, REFLECTIONS, SLEEP & HYDRATION
# ==============================================================================

class MoodLog(TimestampMixin, Base):
    __tablename__ = "mood_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    mood_label: Mapped[str] = mapped_column(String(40), nullable=False)
    mood_score: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    energy_level: Mapped[int] = mapped_column(Integer, default=3, nullable=False)  # 1-5
    stress_level: Mapped[int] = mapped_column(Integer, default=3, nullable=False)  # 1-5
    sleep_quality: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 1-5
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    distress_flag: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class MeditationSession(TimestampMixin, Base):
    __tablename__ = "meditation_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    practice_name: Mapped[str] = mapped_column(String(180), nullable=False)
    practice_type: Mapped[str] = mapped_column(String(60), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ReflectionEntry(TimestampMixin, Base):
    __tablename__ = "reflection_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    cadence: Mapped[str] = mapped_column(String(30), default="ad_hoc", nullable=False)  # ad_hoc | weekly | monthly
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    entry_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)


class SleepLog(TimestampMixin, Base):
    __tablename__ = "sleep_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    bedtime: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    wake_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    duration_hours: Mapped[float] = mapped_column(Float, nullable=False)
    quality_rating: Mapped[int] = mapped_column(Integer, default=3, nullable=False)  # 1-5
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class HydrationLog(TimestampMixin, Base):
    __tablename__ = "hydration_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    amount_ml: Mapped[int] = mapped_column(Integer, nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


# ==============================================================================
# 6. HEALTH WORKSHEETS & VERSIONED ASSESSMENTS
# ==============================================================================

class Questionnaire(TimestampMixin, Base):
    __tablename__ = "questionnaires"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    instrument_type: Mapped[str] = mapped_column(String(60), default="custom_wellness_worksheet", nullable=False)
    disclaimer: Mapped[str] = mapped_column(Text, nullable=False)

    versions: Mapped[list[QuestionnaireVersion]] = relationship(back_populates="questionnaire", cascade="all, delete-orphan")


class QuestionnaireVersion(TimestampMixin, Base):
    __tablename__ = "questionnaire_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    questionnaire_id: Mapped[str] = mapped_column(String(36), ForeignKey("questionnaires.id", ondelete="CASCADE"), index=True)
    version_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    questionnaire: Mapped[Questionnaire] = relationship(back_populates="versions")
    questions: Mapped[list[QuestionnaireQuestion]] = relationship(
        back_populates="version", cascade="all, delete-orphan", order_by="QuestionnaireQuestion.sort_order"
    )


class QuestionnaireQuestion(TimestampMixin, Base):
    __tablename__ = "questionnaire_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    version_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("questionnaire_versions.id", ondelete="CASCADE"), index=True
    )
    key: Mapped[str] = mapped_column(String(80), nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    input_type: Mapped[str] = mapped_column(String(30), nullable=False)  # choice | scale | number | time | boolean
    options_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    conditional_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    version: Mapped[QuestionnaireVersion] = relationship(back_populates="questions")


class AssessmentResponse(TimestampMixin, Base):
    __tablename__ = "assessment_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    questionnaire_id: Mapped[str] = mapped_column(String(36), ForeignKey("questionnaires.id", ondelete="CASCADE"), index=True)
    version_id: Mapped[str] = mapped_column(String(36), ForeignKey("questionnaire_versions.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(30), default="draft", nullable=False)  # draft | submitted
    answers_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    result: Mapped[Optional[AssessmentResult]] = relationship(back_populates="response", uselist=False, cascade="all, delete-orphan")


class AssessmentResult(TimestampMixin, Base):
    __tablename__ = "assessment_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    response_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("assessment_responses.id", ondelete="CASCADE"), unique=True
    )
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    max_score: Mapped[float] = mapped_column(Float, nullable=False)
    band_label: Mapped[str] = mapped_column(String(80), nullable=False)
    scoring_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    recommendations_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    response: Mapped[AssessmentResponse] = relationship(back_populates="result")


# ==============================================================================
# 7. DIGITAL HEALTH CARD, DOCUMENTS, MEDICATIONS & JOURNAL
# ==============================================================================

class HealthProfile(TimestampMixin, Base):
    __tablename__ = "health_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    blood_group: Mapped[Optional[str]] = mapped_column(String(12), nullable=True)
    height_cm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    emergency_contact_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    emergency_contact_relation: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    emergency_contact_phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    relevant_history: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    user: Mapped[User] = relationship(back_populates="health_profile")


class Allergy(TimestampMixin, Base):
    __tablename__ = "allergies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    allergen: Mapped[str] = mapped_column(String(140), nullable=False)
    severity: Mapped[str] = mapped_column(String(30), default="moderate", nullable=False)
    reaction_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class MedicalCondition(TimestampMixin, Base):
    __tablename__ = "medical_conditions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    condition_name: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="active", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Medication(TimestampMixin, Base):
    __tablename__ = "medications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    dosage_note: Mapped[Optional[str]] = mapped_column(String(140), nullable=True)
    schedule_note: Mapped[Optional[str]] = mapped_column(String(140), nullable=True)
    prescribed_by: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class HealthMeasurement(TimestampMixin, Base):
    __tablename__ = "health_measurements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    measurement_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    value_primary: Mapped[float] = mapped_column(Float, nullable=False)
    value_secondary: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[str] = mapped_column(String(30), nullable=False)
    source: Mapped[str] = mapped_column(String(50), default="user_entered", nullable=False)
    verified_clinically: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class MedicalDocument(TimestampMixin, Base):
    __tablename__ = "medical_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="other", nullable=False, index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    document_date: Mapped[Optional[datetime]] = mapped_column(Date, nullable=True)
    extraction_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    extracted_fields_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


class RecordSharingPermission(TimestampMixin, Base):
    __tablename__ = "record_sharing_permissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    recipient_label: Mapped[str] = mapped_column(String(180), nullable=False)
    recipient_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    share_token_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    selected_document_ids_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    include_profile_summary: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    include_measurements: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    consent_confirmed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class HealthJournalEntry(TimestampMixin, Base):
    __tablename__ = "health_journal_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    entry_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    symptoms: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    meals_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    activity_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mood_label: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    sleep_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    energy_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tags_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


# ==============================================================================
# 8. KNOWLEDGE LIBRARY, ARTICLES & BOOKMARKS
# ==============================================================================

class Article(TimestampMixin, Base):
    __tablename__ = "articles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    audience: Mapped[str] = mapped_column(String(40), default="all", nullable=False, index=True)  # all | adolescent | adult | senior
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    body_markdown: Mapped[str] = mapped_column(Text, nullable=False)
    reading_minutes: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    author_label: Mapped[str] = mapped_column(String(140), default="Swastha Assist Editorial Team", nullable=False)
    review_status: Mapped[str] = mapped_column(String(60), default="awaiting_clinical_review", nullable=False)
    safety_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    sources: Mapped[list[ArticleSource]] = relationship(back_populates="article", cascade="all, delete-orphan")


class ArticleSource(TimestampMixin, Base):
    __tablename__ = "article_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    article_id: Mapped[str] = mapped_column(String(36), ForeignKey("articles.id", ondelete="CASCADE"), index=True)
    organization: Mapped[str] = mapped_column(String(180), nullable=False)
    title: Mapped[str] = mapped_column(String(260), nullable=False)
    url: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)

    article: Mapped[Article] = relationship(back_populates="sources")


class Bookmark(TimestampMixin, Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "item_type", "item_id", name="uq_user_bookmark"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    item_type: Mapped[str] = mapped_column(String(40), nullable=False)  # article | recipe | post | yoga_lesson
    item_id: Mapped[str] = mapped_column(String(36), nullable=False)


# ==============================================================================
# 9. SWASTHA AI, RAG KNOWLEDGE BASE & NOTIFICATIONS
# ==============================================================================

class ChatConversation(TimestampMixin, Base):
    __tablename__ = "chat_conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), default="New Wellness Conversation", nullable=False)
    use_personal_context: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    messages: Mapped[list[ChatMessage]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan", order_by="ChatMessage.created_at"
    )


class ChatMessage(TimestampMixin, Base):
    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    conversation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("chat_conversations.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    provider_used: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    is_safety_escalation: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sources_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    proposed_action_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    feedback: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # helpful | not_helpful

    conversation: Mapped[ChatConversation] = relationship(back_populates="messages")


class KnowledgeDocument(TimestampMixin, Base):
    __tablename__ = "knowledge_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    source_org: Mapped[str] = mapped_column(String(180), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    review_status: Mapped[str] = mapped_column(String(60), default="awaiting_clinical_review", nullable=False)


class KnowledgeEmbedding(TimestampMixin, Base):
    __tablename__ = "knowledge_embeddings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("knowledge_documents.id", ondelete="CASCADE"), index=True
    )
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding_json: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)


class Notification(TimestampMixin, Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(40), default="reminder", nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ReminderPreference(TimestampMixin, Base):
    __tablename__ = "reminder_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    in_app_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_opt_in: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    push_opt_in: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    quiet_hours_start: Mapped[str] = mapped_column(String(10), default="22:00", nullable=False)
    quiet_hours_end: Mapped[str] = mapped_column(String(10), default="06:30", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)


# ==============================================================================
# 10. COMMUNITY, PROFESSIONALS, APPOINTMENTS & AUDIT LOGS
# ==============================================================================

class CommunityPost(TimestampMixin, Base):
    __tablename__ = "community_posts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    author_display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    moderation_status: Mapped[str] = mapped_column(String(30), default="published", nullable=False)

    comments: Mapped[list[CommunityComment]] = relationship(back_populates="post", cascade="all, delete-orphan")


class CommunityComment(TimestampMixin, Base):
    __tablename__ = "community_comments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    post_id: Mapped[str] = mapped_column(String(36), ForeignKey("community_posts.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    author_display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    moderation_status: Mapped[str] = mapped_column(String(30), default="published", nullable=False)

    post: Mapped[CommunityPost] = relationship(back_populates="comments")


class CommunityReport(TimestampMixin, Base):
    __tablename__ = "community_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    reporter_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    post_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=True)
    reason: Mapped[str] = mapped_column(String(100), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="open", nullable=False)


class ProfessionalProfile(TimestampMixin, Base):
    __tablename__ = "professional_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    display_name: Mapped[str] = mapped_column(String(180), nullable=False)
    specialization: Mapped[str] = mapped_column(String(120), nullable=False)
    registration_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(40), default="pending_verification", nullable=False)
    availability_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    telemedicine_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Appointment(TimestampMixin, Base):
    __tablename__ = "appointments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    professional_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("professional_profiles.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    provider_name: Mapped[str] = mapped_column(String(180), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="self_tracked", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    event_metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


Index("ix_health_measurements_user_type_date", HealthMeasurement.user_id, HealthMeasurement.measurement_type, HealthMeasurement.measured_at)

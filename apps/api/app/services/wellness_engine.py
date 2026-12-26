from __future__ import annotations

from typing import Dict, List, Optional


ROUTINE_TEMPLATES: Dict[str, dict] = {
    "school_student": {
        "label": "School Student",
        "description": "Balanced around school hours, homework, active play, meals, and adequate sleep for adolescents.",
        "activities": [
            ("Wake Up & Hydration", "health", "06:30", "06:45"),
            ("Light Stretching / Morning Movement", "fitness", "06:45", "07:10"),
            ("Breakfast", "nutrition", "07:15", "07:45"),
            ("School Hours", "study", "08:00", "14:00"),
            ("Lunch & Short Rest", "nutrition", "14:15", "15:00"),
            ("Self Study & Homework", "study", "15:30", "17:30"),
            ("Outdoor Play / Sports", "fitness", "17:30", "18:30"),
            ("Evening Snack", "nutrition", "18:30", "18:50"),
            ("Reading / Creative Hobby", "leisure", "19:00", "20:00"),
            ("Dinner with Family", "nutrition", "20:00", "20:30"),
            ("Screen-Free Wind-Down", "mental_wellness", "21:00", "21:30"),
            ("Sleep", "sleep", "21:30", "06:30"),
        ],
    },
    "university_student": {
        "label": "University Student",
        "description": "Built for lectures, focused study blocks, affordable meals, movement, and consistent sleep.",
        "activities": [
            ("Wake Up & Water", "health", "07:00", "07:20"),
            ("Yoga / Brisk Walk", "fitness", "07:20", "07:55"),
            ("Breakfast", "nutrition", "08:00", "08:30"),
            ("Lectures & Labs", "study", "09:00", "13:00"),
            ("Lunch", "nutrition", "13:00", "13:45"),
            ("Deep Study / Project Work", "study", "14:30", "17:00"),
            ("Evening Tea / Fruit Snack", "nutrition", "17:00", "17:20"),
            ("Strength / Mobility Workout", "fitness", "17:45", "18:30"),
            ("Personal Time / Friends", "leisure", "18:45", "20:00"),
            ("Dinner", "nutrition", "20:00", "20:45"),
            ("Review Tomorrow & Journal", "mental_wellness", "21:45", "22:15"),
            ("Sleep", "sleep", "23:00", "07:00"),
        ],
    },
    "office_professional": {
        "label": "Office Professional",
        "description": "Designed around a standard workday with deliberate movement breaks, balanced meals, and recovery.",
        "activities": [
            ("Wake Up & Hydration", "health", "06:30", "06:45"),
            ("Yoga & Pranayama", "fitness", "06:45", "07:25"),
            ("Breakfast", "nutrition", "07:45", "08:15"),
            ("Commute / Morning Prep", "routine", "08:15", "09:00"),
            ("Focused Work Block", "work", "09:00", "13:00"),
            ("Lunch & 10-Min Walk", "nutrition", "13:00", "14:00"),
            ("Afternoon Work Block", "work", "14:00", "17:30"),
            ("Evening Snack & Stretch", "nutrition", "17:30", "17:50"),
            ("Family / Unwind Time", "leisure", "18:30", "20:00"),
            ("Dinner", "nutrition", "20:00", "20:40"),
            ("Screen-Free Reading / Meditation", "mental_wellness", "21:45", "22:15"),
            ("Sleep", "sleep", "22:30", "06:30"),
        ],
    },
    "remote_worker": {
        "label": "Remote Worker",
        "description": "Clear work-life boundaries, posture breaks, daylight exposure, and structured shutdown ritual.",
        "activities": [
            ("Wake Up & Sunlight Exposure", "health", "07:00", "07:20"),
            ("Home Workout / Mobility", "fitness", "07:20", "08:00"),
            ("Breakfast", "nutrition", "08:15", "08:45"),
            ("Deep Work Session", "work", "09:00", "12:30"),
            ("Lunch Away from Desk", "nutrition", "12:30", "13:30"),
            ("Meetings & Collaboration", "work", "13:30", "17:00"),
            ("Post-Work Walk (Shutdown Ritual)", "fitness", "17:15", "17:50"),
            ("Evening Snack", "nutrition", "17:50", "18:10"),
            ("Personal Learning / Hobbies", "leisure", "18:30", "19:45"),
            ("Dinner", "nutrition", "19:45", "20:30"),
            ("Evening Wind-Down", "mental_wellness", "21:45", "22:30"),
            ("Sleep", "sleep", "23:00", "07:00"),
        ],
    },
    "night_shift": {
        "label": "Night-Shift Worker",
        "description": "Circadian-aware schedule protecting daytime sleep, meal spacing, and gentle light exposure.",
        "activities": [
            ("Protected Daytime Sleep", "sleep", "09:00", "16:30"),
            ("Wake Up & Hydration", "health", "16:30", "16:50"),
            ("Main Meal (Breakfast Equivalent)", "nutrition", "17:15", "18:00"),
            ("Moderate Workout / Yoga", "fitness", "18:15", "18:55"),
            ("Family & Personal Time", "leisure", "19:00", "20:30"),
            ("Light Balanced Pre-Shift Meal", "nutrition", "20:30", "21:00"),
            ("Night Shift Work Block", "work", "22:00", "06:00"),
            ("Mid-Shift Light Snack & Stretch", "nutrition", "02:00", "02:30"),
            ("Commute (Sunglasses Outside)", "routine", "06:15", "07:00"),
            ("Light Dinner & Calm Wind-Down", "nutrition", "07:15", "08:30"),
            ("Dark Quiet Sleep Prep", "mental_wellness", "08:30", "09:00"),
        ],
    },
    "homemaker": {
        "label": "Homemaker",
        "description": "Carves out protected personal wellness, hydration, rest, and movement amid household responsibilities.",
        "activities": [
            ("Wake Up & Quiet Morning Tea", "health", "06:15", "06:40"),
            ("Morning Household Prep", "routine", "06:40", "08:15"),
            ("Breakfast (Sit Down Unhurried)", "nutrition", "08:15", "08:45"),
            ("Morning Yoga / Walk", "fitness", "09:30", "10:15"),
            ("Household Tasks & Cooking", "work", "10:30", "13:00"),
            ("Lunch", "nutrition", "13:00", "13:45"),
            ("Midday Rest / Reading", "mental_wellness", "14:00", "15:00"),
            ("Evening Snack & Hydration", "nutrition", "16:30", "17:00"),
            ("Community / Walk / Family Time", "leisure", "17:30", "19:00"),
            ("Dinner", "nutrition", "20:00", "20:45"),
            ("Wind-Down & Reflection", "mental_wellness", "21:45", "22:15"),
            ("Sleep", "sleep", "22:30", "06:15"),
        ],
    },
    "senior_citizen": {
        "label": "Senior Citizen",
        "description": "Gentle, accessible pacing with morning sunlight, light mobility, medication organization, and social time.",
        "activities": [
            ("Wake Up & Warm Water", "health", "06:00", "06:20"),
            ("Gentle Walk & Morning Sunlight", "fitness", "06:30", "07:15"),
            ("Chair / Gentle Yoga & Pranayama", "mental_wellness", "07:30", "08:00"),
            ("Breakfast & Morning Medicines Check", "nutrition", "08:15", "09:00"),
            ("Reading / Gardening / Hobbies", "leisure", "09:30", "11:30"),
            ("Lunch", "nutrition", "12:45", "13:30"),
            ("Afternoon Rest", "sleep", "13:45", "14:45"),
            ("Evening Tea & Fruit", "nutrition", "16:30", "17:00"),
            ("Social Time / Family Call / Walk", "leisure", "17:15", "18:30"),
            ("Light Dinner", "nutrition", "19:30", "20:15"),
            ("Evening Relaxation & Calm Breathing", "mental_wellness", "21:00", "21:30"),
            ("Sleep", "sleep", "21:45", "06:00"),
        ],
    },
    "weekend": {
        "label": "Balanced Weekend",
        "description": "Restorative pacing for meal prep, outdoor movement, family connection, and weekly reflection.",
        "activities": [
            ("Unhurried Wake Up & Water", "health", "07:30", "08:00"),
            ("Longer Yoga / Nature Walk", "fitness", "08:00", "09:00"),
            ("Wholesome Breakfast", "nutrition", "09:15", "10:00"),
            ("Weekly Grocery & Meal Prep", "routine", "10:30", "12:00"),
            ("Lunch", "nutrition", "13:00", "13:45"),
            ("Rest / Reading / Hobbies", "leisure", "14:00", "16:30"),
            ("Evening Tea & Friends/Family", "leisure", "17:00", "19:00"),
            ("Dinner", "nutrition", "19:45", "20:30"),
            ("Know Yourself Weekly Reflection", "mental_wellness", "21:15", "21:45"),
            ("Sleep", "sleep", "23:00", "07:30"),
        ],
    },
}


def time_to_minutes(hhmm: str) -> int:
    try:
        parts = hhmm.strip().split(":")
        h = int(parts[0])
        m = int(parts[1])
        return h * 60 + m
    except (ValueError, IndexError):
        return 0


def calculate_duration_minutes(start_time: str, end_time: str) -> int:
    start = time_to_minutes(start_time)
    end = time_to_minutes(end_time)
    if end <= start:
        return (24 * 60 - start) + end  # Handles overnight blocks like sleep / night shift
    return end - start


def analyze_routine_activities(activities: list) -> dict:
    totals: Dict[str, int] = {
        "sleep": 0,
        "work_study": 0,
        "fitness": 0,
        "nutrition": 0,
        "mental_wellness": 0,
        "leisure": 0,
        "other": 0,
    }
    overlaps: List[dict] = []
    intervals = []

    for act in activities:
        dur = act.duration_minutes or calculate_duration_minutes(act.start_time, act.end_time)
        cat = (act.category or "other").lower()
        if cat == "sleep":
            totals["sleep"] += dur
        elif cat in ("work", "study"):
            totals["work_study"] += dur
        elif cat == "fitness":
            totals["fitness"] += dur
        elif cat == "nutrition":
            totals["nutrition"] += dur
        elif cat == "mental_wellness":
            totals["mental_wellness"] += dur
        elif cat == "leisure":
            totals["leisure"] += dur
        else:
            totals["other"] += dur

        s = time_to_minutes(act.start_time)
        e = time_to_minutes(act.end_time)
        if e > s:
            intervals.append((s, e, act.title))

    intervals.sort(key=lambda x: x[0])
    for i in range(len(intervals) - 1):
        s1, e1, t1 = intervals[i]
        s2, e2, t2 = intervals[i + 1]
        if s2 < e1:
            overlaps.append({"first": t1, "second": t2, "overlap_minutes": e1 - s2})

    total_allocated = sum(totals.values())
    unallocated = max(0, 1440 - total_allocated)

    recommendations: List[str] = []
    sleep_hours = round(totals["sleep"] / 60.0, 1)
    if totals["sleep"] > 0 and totals["sleep"] < 420:
        recommendations.append(
            f"Your scheduled sleep is {sleep_hours} hours. Most adults benefit from 7–9 hours of regular sleep."
        )
    if totals["fitness"] < 25:
        recommendations.append(
            "Consider adding a 20–30 minute movement block (walk, stretching, or beginner yoga) to balance your day."
        )
    if totals["work_study"] > 600:
        recommendations.append(
            "Work/study exceeds 10 hours. Adding brief hydration and stretch breaks can help sustain focus without fatigue."
        )
    if totals["nutrition"] < 45:
        recommendations.append(
            "Scheduled meal time is brief. Unhurried, regular meals support digestion and steady energy."
        )
    if overlaps:
        recommendations.append(
            f"Detected {len(overlaps)} overlapping activity block(s). Adjusting start/end times will make the plan more realistic."
        )
    if not recommendations:
        recommendations.append(
            "Your routine looks well-balanced across rest, movement, meals, and focus time."
        )

    return {
        "totals_minutes": totals,
        "totals_hours": {k: round(v / 60.0, 1) for k, v in totals.items()},
        "allocated_minutes": total_allocated,
        "unallocated_minutes": unallocated,
        "overlaps": overlaps,
        "recommendations": recommendations,
    }


def calculate_safe_bmi_and_energy(
    *,
    age_years: Optional[int],
    height_cm: Optional[float],
    weight_kg: Optional[float],
    gender: Optional[str],
    activity_level: Optional[str],
) -> dict:
    """Calculate BMI in kg/m² with strict minor safeguards and clear limitations."""
    if age_years is not None and age_years < 18:
        return {
            "eligible_for_adult_bmi": False,
            "bmi": None,
            "category": None,
            "estimated_daily_energy_kcal": None,
            "formula_note": (
                "Adult BMI classifications and weight-loss calorie targets are not applied to individuals under 18. "
                "Growth patterns in children and adolescents require age- and sex-specific growth charts reviewed by a pediatrician."
            ),
            "limitations": [
                "No restrictive diets or calorie deficits are generated for minors.",
                "Focus on regular balanced meals, hydration, play/movement, and sufficient sleep.",
            ],
        }

    if not height_cm or not weight_kg or height_cm <= 0 or weight_kg <= 0:
        return {
            "eligible_for_adult_bmi": True,
            "bmi": None,
            "category": None,
            "estimated_daily_energy_kcal": None,
            "formula_note": "Add your height (cm) and weight (kg) in your profile or Health Card to calculate adult BMI.",
            "limitations": [],
        }

    height_m = height_cm / 100.0
    bmi = round(weight_kg / (height_m * height_m), 1)
    if bmi < 18.5:
        category = "Below standard adult range (< 18.5)"
    elif bmi < 25.0:
        category = "Within standard adult range (18.5–24.9)"
    elif bmi < 30.0:
        category = "Above standard adult range (25.0–29.9)"
    else:
        category = "Markedly above standard adult range (≥ 30.0)"

    # Documented Mifflin-St Jeor equation (only when age & gender provided)
    tdee = None
    energy_note = "Provide age and sex/gender if you want an approximate maintenance energy estimate (Mifflin-St Jeor)."
    if age_years and gender and gender.lower() in ("male", "female"):
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age_years)
        bmr = bmr + 5 if gender.lower() == "male" else bmr - 161
        factors = {
            "sedentary": 1.2,
            "light": 1.375,
            "moderate": 1.55,
            "active": 1.725,
            "very_active": 1.9,
        }
        mult = factors.get((activity_level or "moderate").lower(), 1.375)
        tdee = round(bmr * mult)
        energy_note = f"Estimated maintenance energy using Mifflin-St Jeor (activity multiplier {mult})."

    return {
        "eligible_for_adult_bmi": True,
        "bmi": bmi,
        "category": category,
        "estimated_daily_energy_kcal": tdee,
        "formula_note": energy_note,
        "limitations": [
            "BMI is a rough screening ratio (weight kg / height m²) — it does not distinguish muscle, bone, or fat distribution.",
            "South Asian populations may experience cardiometabolic risk at lower BMI thresholds; consult a doctor for personal interpretation.",
            "Energy estimates are approximate non-prescriptive maintenance figures, not medical targets.",
        ],
    }


def minutes_to_time(total_minutes: int) -> str:
    wrapped = total_minutes % (24 * 60)
    return f"{wrapped // 60:02d}:{wrapped % 60:02d}"


def shift_template_activities(activities: list, wake_time: Optional[str]) -> list:
    """Shift a routine template's start/end times to match the user's real wake-up time."""
    if not wake_time or not activities:
        return activities
    base_start = time_to_minutes(activities[0][2])
    target_start = time_to_minutes(wake_time)
    delta = target_start - base_start
    if abs(delta) < 5:
        return activities
    shifted = []
    for title, cat, st, en in activities:
        ns = minutes_to_time(time_to_minutes(st) + delta)
        ne = minutes_to_time(time_to_minutes(en) + delta)
        shifted.append((title, cat, ns, ne))
    return shifted


def estimate_food_expenditure(
    food_budget: Optional[str],
    monthly_budget_inr: Optional[int] = None,
) -> dict:
    """Return transparent household grocery expenditure benchmarks in INR."""
    tier_map = {
        "budget": (2800, 3500, "Budget-conscious"),
        "moderate": (4800, 7000, "Moderate"),
        "comfortable": (8500, 12000, "Comfortable"),
        "flexible": (12500, 16000, "Flexible"),
    }
    low, high, label = tier_map.get((food_budget or "moderate").lower(), (4800, 7000, "Moderate"))
    monthly = int(monthly_budget_inr) if monthly_budget_inr and monthly_budget_inr > 0 else round((low + high) / 2)
    return {
        "tier_label": label,
        "monthly_inr": monthly,
        "weekly_inr": round(monthly / 4.3),
        "daily_inr": round(monthly / 30),
        "note": "Approximate single-person Indian home-cooking reference estimate (varies by city & season).",
    }


def generate_initial_plan_summary(
    profile,
    *,
    blood_group: Optional[str] = None,
    allergies: Optional[List[str]] = None,
    conditions: Optional[List[str]] = None,
    medications: Optional[List[str]] = None,
    height_cm: Optional[float] = None,
    weight_kg: Optional[float] = None,
) -> dict:
    """Transparent rule-based summary explaining what shaped the user's starter plan."""
    factors = []
    recommendations = []

    if profile.age_years is not None:
        if profile.age_years < 18:
            factors.append(f"Age: {profile.age_years} yrs (Minor safeguards enabled)")
            recommendations.append("Prioritize 8–9 hours of sleep, balanced meals, and joyful daily movement — no restrictive diets.")
        elif profile.age_years >= 60:
            factors.append(f"Age: {profile.age_years} yrs (Senior-friendly pacing)")
            recommendations.append("Include gentle morning walks, chair yoga or mobility sessions, and organized medication reminders.")
        else:
            factors.append(f"Age: {profile.age_years} yrs (Adult)")
            recommendations.append("Balance work/study blocks with scheduled meal times and 25–35 minutes of daily movement.")

    if profile.region:
        factors.append(f"State / UT: {profile.region}")
    if blood_group:
        factors.append(f"Blood group synced to Health Card: {blood_group}")
    if profile.religion and profile.religion != "Prefer not to say":
        factors.append(f"Cultural preference noted: {profile.religion}")

    if profile.wake_time and profile.bedtime:
        sleep_mins = calculate_duration_minutes(profile.bedtime, profile.wake_time)
        sleep_hrs = round(sleep_mins / 60.0, 1)
        factors.append(f"Sleep window: {profile.bedtime} → {profile.wake_time} ({sleep_hrs} hrs)")
        if sleep_hrs < 7:
            recommendations.append(f"Your planned sleep window is {sleep_hrs} hrs — consider winding down 30–45 minutes earlier toward 7–9 hrs.")

    if profile.shift_work:
        factors.append("Shift work enabled")
        recommendations.append("Use the Night-Shift routine template to protect daytime sleep and steady meal spacing.")
    elif profile.profession:
        factors.append(f"Profession: {profile.profession}")
    elif profile.work_status:
        factors.append(f"Status: {profile.work_status}")

    bmi_info = calculate_safe_bmi_and_energy(
        age_years=profile.age_years,
        height_cm=height_cm,
        weight_kg=weight_kg,
        gender=profile.gender,
        activity_level=profile.activity_level,
    )
    if bmi_info.get("bmi"):
        factors.append(f"Adult BMI context: {bmi_info['bmi']} kg/m²")

    if allergies:
        factors.append(f"Allergies flagged: {', '.join(allergies[:4])}")
        recommendations.append(f"Check allergen labels carefully before trying recipes containing {', '.join(allergies[:3])}.")
    if conditions:
        factors.append(f"Conditions noted: {', '.join(conditions[:4])}")
    if medications:
        factors.append(f"Medications logged privately in Health Card: {len(medications)}")

    if profile.dietary_preference:
        factors.append(f"Diet: {profile.dietary_preference} · {profile.regional_cuisine or 'Pan-India'}")
        recommendations.append(
            f"Meals prioritize {profile.dietary_preference} choices adapted to {profile.regional_cuisine or 'Indian home cooking'}"
            f" ({(profile.cooking_availability or '30_45_min').replace('_', ' ')})."
        )

    budget = estimate_food_expenditure(profile.food_budget, getattr(profile, "monthly_food_budget_inr", None))
    factors.append(f"Grocery budget target: ₹{budget['monthly_inr']:,}/month (~₹{budget['weekly_inr']:,}/week)")

    if profile.fitness_experience:
        factors.append(f"Activity: {profile.activity_level or 'moderate'} · Fitness: {profile.fitness_experience}")
        recommendations.append(f"Start with {profile.fitness_experience}-level workouts and Yoga Academy lessons.")

    goals = profile.wellness_goals_json or []
    if goals:
        factors.append(f"Selected focuses ({len(goals)}): {', '.join(goals[:5])}")

    if not factors:
        factors.append("Default general wellness setup (you can update your profile anytime)")

    return {
        "influencing_factors": factors,
        "starter_recommendations": recommendations,
        "food_expenditure": budget,
        "bmi_context": bmi_info,
        "method": "Transparent deterministic rules + optional live Gemini AI analysis (non-clinical wellness planning)",
    }

from __future__ import annotations

from typing import Dict, List


def score_assessment(slug: str, answers: Dict[str, object]) -> dict:
    """Transparent, non-clinical scoring for custom Swastha Assist wellness worksheets."""
    if slug == "healthy-sleep":
        return _score_sleep_assessment(answers)
    if slug == "sanitation-hygiene":
        return _score_hygiene_assessment(answers)
    return _score_generic_assessment(answers)


def _to_float(val: object, default: float = 0.0) -> float:
    try:
        return float(val)  # type: ignore[arg-type]
    except (ValueError, TypeError):
        return default


def _score_sleep_assessment(answers: Dict[str, object]) -> dict:
    score = 0.0
    max_score = 100.0
    recs: List[str] = []

    hours = _to_float(answers.get("sleep_hours"), 7.0)
    if 7.0 <= hours <= 9.0:
        score += 25
    elif 6.0 <= hours < 7.0 or 9.0 < hours <= 10.0:
        score += 15
        recs.append("Aim gradually toward 7–9 hours of consistent sleep most nights.")
    else:
        score += 5
        recs.append("Your reported sleep duration is well outside the typical adult range; prioritize protected sleep time.")

    latency = str(answers.get("fall_asleep_time", "15_30"))
    if latency == "under_15":
        score += 15
    elif latency == "15_30":
        score += 12
    else:
        score += 5
        recs.append("Try a calm 30-minute wind-down (dim lights, reading, or slow breathing) to ease sleep onset.")

    awakenings = str(answers.get("night_awakenings", "sometimes"))
    if awakenings == "rarely":
        score += 15
    elif awakenings == "sometimes":
        score += 9
    else:
        score += 4
        recs.append("Frequent awakenings can disrupt rest; limit heavy meals and excess fluids close to bedtime.")

    restfulness = _to_float(answers.get("restfulness_scale"), 3.0)
    score += min(15.0, max(0.0, restfulness * 3.0))

    daytime_sleepiness = str(answers.get("daytime_sleepiness", "sometimes"))
    if daytime_sleepiness == "rarely":
        score += 10
    elif daytime_sleepiness == "sometimes":
        score += 6
    else:
        score += 2
        recs.append("Regular daylight exposure and brief movement breaks can help reduce daytime sluggishness.")

    caffeine = str(answers.get("caffeine_timing", "afternoon"))
    if caffeine in ("none", "morning_only"):
        score += 10
    elif caffeine == "afternoon":
        score += 6
        recs.append("Avoid chai, coffee, or cola within 6 hours of bedtime to support deeper sleep.")
    else:
        score += 2
        recs.append("Evening caffeine significantly delays restorative sleep; consider caffeine-free herbal infusions later in the day.")

    screens = str(answers.get("screens_before_bed", "sometimes"))
    if screens == "rarely":
        score += 10
    elif screens == "sometimes":
        score += 6
    else:
        score += 2
        recs.append("Setting phones aside 45 minutes before sleep can help your internal clock settle.")

    if str(answers.get("breathing_concerns", "no")) == "yes":
        recs.append(
            "Because you reported snoring or breathing pauses during sleep, consider mentioning this to a qualified doctor for proper evaluation."
        )
    if str(answers.get("shift_work", "no")) == "yes":
        recs.append(
            "For shift workers: keep the bedroom dark and cool during daytime sleep, and use consistent wake routines."
        )

    score = round(min(max_score, score), 1)
    if score >= 80:
        band = "Strong Sleep Habits"
    elif score >= 60:
        band = "Steady Foundation — Room to Refine"
    else:
        band = "Needs Supportive Attention"

    if not recs:
        recs.append("Maintain your consistent wake-up time and restful evening routine.")

    return {
        "score": score,
        "max_score": max_score,
        "band_label": band,
        "scoring_explanation": (
            "Weighted custom wellness score (100 points total): Sleep duration (25), Sleep onset (15), "
            "Night awakenings (15), Restfulness rating (15), Daytime alertness (10), Caffeine timing (10), Screen habits (10). "
            "This is a non-clinical educational self-reflection tool, not a sleep disorder diagnosis."
        ),
        "recommendations": recs,
    }


def _score_hygiene_assessment(answers: Dict[str, object]) -> dict:
    score = 0.0
    max_score = 100.0
    recs: List[str] = []

    checks = [
        ("handwash_meals", 15, "Wash hands with soap and clean water before meals and after using the washroom."),
        ("handwash_20s", 10, "Lather soap for at least 20 seconds, covering fingertips, thumbs, and between fingers."),
        ("oral_hygiene", 15, "Brush teeth twice daily and rinse after meals to support oral health."),
        ("drinking_water_safety", 15, "Use filtered, boiled, or safely treated drinking water stored in clean covered vessels."),
        ("food_hygiene", 15, "Keep raw and cooked foods separate, wash produce thoroughly, and refrigerate leftovers promptly."),
        ("kitchen_cleanliness", 10, "Sanitize countertops and replace/wash kitchen cloths regularly."),
        ("waste_management", 10, "Segregate wet and dry household waste and empty bins daily to deter pests."),
        ("environment_cleanliness", 10, "Avoid stagnant water around living spaces and maintain good natural ventilation."),
    ]

    for key, pts, tip in checks:
        val = str(answers.get(key, "sometimes")).lower()
        if val in ("always", "yes", "daily_twice", "filtered_or_boiled", "covered_segregated"):
            score += pts
        elif val in ("often", "mostly", "sometimes", "covered_only"):
            score += pts * 0.6
            recs.append(tip)
        else:
            recs.append(tip)

    score = round(min(max_score, score), 1)
    if score >= 85:
        band = "Consistent Hygiene Practices"
    elif score >= 65:
        band = "Good Practices — Minor Gaps"
    else:
        band = "Opportunities to Strengthen Daily Hygiene"

    if not recs:
        recs.append("Your everyday personal, kitchen, and environmental hygiene habits look well established.")

    return {
        "score": score,
        "max_score": max_score,
        "band_label": band,
        "scoring_explanation": (
            "Weighted custom wellness score (100 points total): Handwashing (25), Oral hygiene (15), "
            "Safe drinking water (15), Food hygiene (15), Kitchen cleanliness (10), Waste management (10), "
            "Living environment (10). Educational self-assessment only."
        ),
        "recommendations": recs[:5],
    }


def _score_generic_assessment(answers: Dict[str, object]) -> dict:
    numeric_vals = []
    for v in answers.values():
        if isinstance(v, (int, float)):
            numeric_vals.append(float(v))
    if numeric_vals:
        avg = sum(numeric_vals) / len(numeric_vals)
        score = round(min(100.0, avg * 20.0), 1)
    else:
        score = 70.0
    return {
        "score": score,
        "max_score": 100.0,
        "band_label": "Self-Reflection Completed",
        "scoring_explanation": "Custom wellness worksheet summary based on your responses.",
        "recommendations": ["Review your answers periodically to notice helpful habit patterns."],
    }

from __future__ import annotations

from fastapi import APIRouter, Query

from app.services.charaka_data import (
    ACHARA_RASAYANA,
    AGRYA_STAPLES,
    ANUPANA_PRINCIPLES,
    CLASSICAL_FOOD_TAXONOMY,
    CULINARY_YAVAGU_GRUELS,
    DINACHARYA_PRACTICES,
    EDITION_SCOPE,
    EIGHTEEN_ANTAGONISM_CATEGORIES,
    EIGHT_DIET_VARIABLES,
    EIGHT_STHANAS,
    ERRATA_CORRECTED,
    EXCLUDED_FOR_SAFETY,
    EXERCISE_GUIDELINES,
    FIVE_MAHABHUTAS,
    FOUR_AGNI_TYPES,
    GRADUAL_HABIT_CHANGE,
    HEALTH_DISCLAIMER,
    LAND_CLIMATES,
    LIFE_STAGES,
    MAHAKASHAYA_GROUPS,
    MEDHYA_RASAYANAS,
    MENTAL_REFLECTION_QUALITIES,
    NINE_RULES_OF_EATING,
    SEVEN_DHATUS,
    SIX_RASAS,
    SIX_SEASONS,
    STOMACH_THIRD_RULE,
    SUPERVISED_THERAPIES_OVERVIEW,
    TEN_ADMIN_TIMES,
    THIRTEEN_NATURAL_URGES,
    THREE_DOSHAS,
    TWENTY_GUNAS_CORRECTED,
    VIRUDDHA_AHARA_PAIRS,
    check_food_pairing,
    get_current_season,
)

router = APIRouter(prefix="/charaka", tags=["Charaka Samhita (Classical Wellness Reference)"])


@router.get("/overview")
def charaka_overview():
    return {
        "scope": EDITION_SCOPE,
        "eight_sthanas": EIGHT_STHANAS,
        "total_chapters_corrected": sum(s["chapters"] for s in EIGHT_STHANAS),
        "errata_corrected": ERRATA_CORRECTED,
        "excluded_for_safety": EXCLUDED_FOR_SAFETY,
        "current_season": get_current_season(),
    }


@router.get("/principles")
def charaka_principles():
    return {
        "disclaimer": HEALTH_DISCLAIMER,
        "doshas": THREE_DOSHAS,
        "twenty_gunas_corrected": TWENTY_GUNAS_CORRECTED,
        "five_mahabhutas": FIVE_MAHABHUTAS,
        "six_rasas": SIX_RASAS,
        "four_agni_types": FOUR_AGNI_TYPES,
        "seven_dhatus": SEVEN_DHATUS,
        "life_stages": LIFE_STAGES,
        "land_climates": LAND_CLIMATES,
    }


@router.get("/seasons")
def charaka_seasons():
    return {
        "disclaimer": HEALTH_DISCLAIMER,
        "current_season": get_current_season(),
        "seasons": SIX_SEASONS,
        "citation": "Su6, Su17#114",
    }


@router.get("/daily-living")
def charaka_daily_living():
    return {
        "disclaimer": HEALTH_DISCLAIMER,
        "dinacharya": DINACHARYA_PRACTICES,
        "exercise_guidelines": EXERCISE_GUIDELINES,
        "thirteen_natural_urges": THIRTEEN_NATURAL_URGES,
        "gradual_habit_change": GRADUAL_HABIT_CHANGE,
        "mental_reflection_qualities": MENTAL_REFLECTION_QUALITIES,
    }


@router.get("/nutrition-wisdom")
def charaka_nutrition_wisdom():
    return {
        "disclaimer": HEALTH_DISCLAIMER,
        "nine_rules_of_eating": NINE_RULES_OF_EATING,
        "eight_diet_variables": EIGHT_DIET_VARIABLES,
        "stomach_third_rule": STOMACH_THIRD_RULE,
        "classical_food_taxonomy": CLASSICAL_FOOD_TAXONOMY,
        "agrya_staples": AGRYA_STAPLES,
        "viruddha_ahara_pairs": VIRUDDHA_AHARA_PAIRS,
        "eighteen_antagonism_categories": EIGHTEEN_ANTAGONISM_CATEGORIES,
        "anupana_principles": ANUPANA_PRINCIPLES,
    }


@router.get("/rasayana-and-herbs")
def charaka_rasayana_and_herbs():
    return {
        "disclaimer": HEALTH_DISCLAIMER,
        "achara_rasayana": ACHARA_RASAYANA,
        "medhya_rasayanas": MEDHYA_RASAYANAS,
        "mahakashaya_groups": MAHAKASHAYA_GROUPS,
        "mahakashaya_note": (
            "Charaka Su4 overview names 50 extractive categories; Group VIII's detailed listing "
            "omits anti-tussive (#36), and two groups list 9 herbs instead of 10 in the reference handbook. "
            "Shown strictly as historical botanical categories — NO self-dosing instructions."
        ),
        "culinary_yavagu_gruels": CULINARY_YAVAGU_GRUELS,
        "supervised_therapies": SUPERVISED_THERAPIES_OVERVIEW,
        "ten_admin_times_summary": TEN_ADMIN_TIMES,
    }


@router.get("/check-food-pairing")
def charaka_check_food_pairing(
    item_a: str = Query(..., min_length=2, max_length=80),
    item_b: str = Query(..., min_length=2, max_length=80),
):
    return check_food_pairing(item_a, item_b)

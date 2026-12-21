from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.models.entities import (
    Bookmark,
    FoodItem,
    FoodLog,
    GroceryList,
    GroceryListItem,
    HealthProfile,
    MealPlan,
    MealPlanItem,
    MedicalCondition,
    Recipe,
    RecipeIngredient,
    User,
    UserProfile,
)
from app.services.wellness_engine import calculate_safe_bmi_and_energy

router = APIRouter(tags=["Nutrition, Foods, Recipes & Meal Plans"])


class GenerateMealPlanRequest(BaseModel):
    title: str = "My Weekly Indian Meal Plan"
    dietary_preference: str = "vegetarian"


class SwapMealRequest(BaseModel):
    recipe_id: str


class GroceryToggleRequest(BaseModel):
    checked: bool


class CustomGroceryItemRequest(BaseModel):
    item_name: str = Field(min_length=2, max_length=160)
    quantity_label: str = "1 unit"
    category: str = "pantry"


class FoodLogCreateRequest(BaseModel):
    log_date: Optional[date] = None
    meal_slot: str = Field(pattern="^(breakfast|mid_morning|lunch|evening_snack|dinner)$")
    item_name: Optional[str] = Field(default=None, max_length=200)
    serving_label: str = "1 serving"
    servings: float = Field(default=1.0, ge=0.25, le=20.0)
    energy_kcal: float = Field(default=0.0, ge=0, le=5000)
    protein_g: float = Field(default=0.0, ge=0, le=300)
    carbs_g: float = Field(default=0.0, ge=0, le=600)
    fat_g: float = Field(default=0.0, ge=0, le=300)
    fiber_g: float = Field(default=0.0, ge=0, le=150)
    food_id: Optional[str] = None
    recipe_id: Optional[str] = None


@router.get("/nutrition/diary")
def get_food_diary(
    log_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    target_date = log_date or date.today()
    rows = (
        db.query(FoodLog)
        .filter(FoodLog.user_id == current_user.id, FoodLog.log_date == target_date)
        .order_by(FoodLog.created_at)
        .all()
    )
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    metrics = calculate_safe_bmi_and_energy(
        age_years=profile.age_years if profile else None,
        height_cm=hp.height_cm if hp else None,
        weight_kg=hp.weight_kg if hp else None,
        gender=profile.gender if profile else None,
        activity_level=profile.activity_level if profile else None,
    )
    # Never display restrictive or calorie-limit targets to minors
    target_kcal = metrics["estimated_daily_energy_kcal"] if metrics["eligible_for_adult_bmi"] else None
    totals = {
        "energy_kcal": round(sum(r.energy_kcal for r in rows), 1),
        "protein_g": round(sum(r.protein_g for r in rows), 1),
        "carbs_g": round(sum(r.carbs_g for r in rows), 1),
        "fat_g": round(sum(r.fat_g for r in rows), 1),
        "fiber_g": round(sum(r.fiber_g for r in rows), 1),
    }
    return {
        "date": str(target_date),
        "eligible_for_energy_target": bool(metrics["eligible_for_adult_bmi"]),
        "reference_energy_kcal": target_kcal,
        "reference_macros": {
            "protein_g": round((target_kcal * 0.20) / 4) if target_kcal else None,
            "carbs_g": round((target_kcal * 0.52) / 4) if target_kcal else None,
            "fat_g": round((target_kcal * 0.28) / 9) if target_kcal else None,
            "fiber_g": 28 if target_kcal else None,
        },
        "totals": totals,
        "entries": [
            {
                "id": r.id,
                "meal_slot": r.meal_slot,
                "item_name": r.item_name,
                "serving_label": r.serving_label,
                "servings": r.servings,
                "energy_kcal": r.energy_kcal,
                "protein_g": r.protein_g,
                "carbs_g": r.carbs_g,
                "fat_g": r.fat_g,
                "fiber_g": r.fiber_g,
            }
            for r in rows
        ],
    }


@router.post("/nutrition/diary", status_code=201)
def add_food_log(
    payload: FoodLogCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ld = payload.log_date or date.today()
    mult = payload.servings
    name = (payload.item_name or "").strip()
    serving_label = payload.serving_label
    kcal, pro, carb, fat, fib = payload.energy_kcal, payload.protein_g, payload.carbs_g, payload.fat_g, payload.fiber_g

    if payload.food_id:
        f = db.query(FoodItem).filter(FoodItem.id == payload.food_id).first()
        if not f:
            raise HTTPException(status_code=404, detail="Food item not found.")
        name = f.name
        serving_label = f"{mult:g} × {f.serving_label}"
        if f.nutrients:
            kcal = round((f.nutrients.energy_kcal or 0) * mult, 1)
            pro = round((f.nutrients.protein_g or 0) * mult, 1)
            carb = round((f.nutrients.carbs_g or 0) * mult, 1)
            fat = round((f.nutrients.fat_g or 0) * mult, 1)
            fib = round((f.nutrients.fiber_g or 0) * mult, 1)
    elif payload.recipe_id:
        r = db.query(Recipe).filter(Recipe.id == payload.recipe_id).first()
        if not r:
            raise HTTPException(status_code=404, detail="Recipe not found.")
        name = r.title
        serving_label = f"{mult:g} × {r.portion_description}"
        kcal = round((r.energy_kcal_per_serving or 0) * mult, 1)
        pro = round((r.protein_g_per_serving or 0) * mult, 1)
        carb = round((r.carbs_g_per_serving or 0) * mult, 1)
        fat = round((r.fat_g_per_serving or 0) * mult, 1)
        fib = round(4.0 * mult, 1)  # conservative household estimate when recipe fiber unset
    else:
        if not name:
            raise HTTPException(status_code=400, detail="Please enter a food name or choose from the database.")
        kcal, pro, carb, fat, fib = round(kcal * mult, 1), round(pro * mult, 1), round(carb * mult, 1), round(fat * mult, 1), round(fib * mult, 1)

    entry = FoodLog(
        user_id=current_user.id,
        log_date=ld,
        meal_slot=payload.meal_slot,
        item_name=name[:200],
        serving_label=serving_label[:100],
        servings=mult,
        energy_kcal=kcal,
        protein_g=pro,
        carbs_g=carb,
        fat_g=fat,
        fiber_g=fib,
        food_id=payload.food_id,
        recipe_id=payload.recipe_id,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "item_name": entry.item_name, "energy_kcal": entry.energy_kcal}


@router.delete("/nutrition/diary/{entry_id}")
def delete_food_log(entry_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(FoodLog).filter(FoodLog.id == entry_id, FoodLog.user_id == current_user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Food log entry not found.")
    db.delete(entry)
    db.commit()
    return {"message": "Food entry removed."}


@router.get("/nutrition/profile-metrics")
def get_nutrition_metrics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    return calculate_safe_bmi_and_energy(
        age_years=profile.age_years if profile else None,
        height_cm=hp.height_cm if hp else None,
        weight_kg=hp.weight_kg if hp else None,
        gender=profile.gender if profile else None,
        activity_level=profile.activity_level if profile else None,
    )


@router.get("/nutrition/cuisine-advisor")
def get_cuisine_diet_advisor(
    cuisine: Optional[str] = Query(default=None),
    focus_override: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cuisine & Diet Focus Advisor inspired by the taxonomy of rag_ready_chunks.txt
    (Indian / Italian / Mexican / Chinese × Balanced / Lower-Carb / Lower-Sodium).
    Uses safe deterministic educational rules & the user's real Health Card profile —
    never uses corrupted synthetic dataset numbers or diagnoses medical conditions.
    """
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    hp = db.query(HealthProfile).filter(HealthProfile.user_id == current_user.id).first()
    conditions = [
        c.condition_name.lower()
        for c in db.query(MedicalCondition).filter(MedicalCondition.user_id == current_user.id).all()
    ]
    is_minor = bool(profile and profile.is_minor) or bool(profile and profile.age_years and profile.age_years < 18)

    # Transparent rule-based diet focus suggestion (non-clinical!)
    factors: list[str] = []
    if is_minor:
        suggested_focus = "balanced"
        factors.append("Minor safeguard active (<18): only balanced, non-restrictive everyday meals are suggested.")
    elif any(k in c for c in conditions for k in ("hypertension", "blood pressure", "bp")):
        suggested_focus = "low_sodium"
        factors.append("Your Health Card notes a blood-pressure related condition — highlighting lower-sodium seasoning habits.")
    elif any(k in c for c in conditions for k in ("diabetes", "glucose", "sugar")):
        suggested_focus = "low_carb"
        factors.append("Your Health Card notes a glucose/diabetes-related condition — highlighting fiber-forward, balanced-carb meals.")
    else:
        suggested_focus = "balanced"
        factors.append("No glucose or blood-pressure restriction noted — starting with a balanced whole-food focus.")

    if profile and profile.activity_level:
        factors.append(f"Activity level: {profile.activity_level}")
    if hp and hp.height_cm and hp.weight_kg and not is_minor:
        bmi = round(hp.weight_kg / ((hp.height_cm / 100.0) ** 2), 1)
        factors.append(f"Adult BMI context: {bmi} kg/m²")

    active_focus = (focus_override or suggested_focus).lower()
    if is_minor:
        active_focus = "balanced"
    if active_focus not in ("balanced", "low_carb", "low_sodium"):
        active_focus = "balanced"

    focus_meta = {
        "balanced": {
            "label": "Balanced Whole-Food",
            "guidance": "Combine whole grains/millets, pulses or quality protein, seasonal vegetables, and healthy fats across regular meals.",
        },
        "low_carb": {
            "label": "Lower-Carb / Glycemic-Aware",
            "guidance": "Emphasize non-starchy vegetables, dals/legumes, paneer/tofu/eggs, and modest portions of whole grains to avoid sharp energy swings. Consult a doctor for personal diabetes management.",
        },
        "low_sodium": {
            "label": "Lower-Sodium / Heart-Friendly",
            "guidance": "Favor fresh herbs, garlic, ginger, lime, and toasted spices over excess table salt, pickles, packaged soups, or heavy sauces. Consult a doctor for personal BP management.",
        },
    }

    # Fetch matching real curated recipes
    all_recipes = db.query(Recipe).all()
    if cuisine and cuisine.lower() not in ("all", "any"):
        c_low = cuisine.lower()
        if c_low == "indian":
            pool = [r for r in all_recipes if r.region.lower() not in ("italian", "mexican", "chinese")]
        else:
            pool = [r for r in all_recipes if r.region.lower() == c_low]
    else:
        pool = all_recipes

    if active_focus == "low_carb":
        matched = [r for r in pool if (r.carbs_g_per_serving or 99) <= 36 or "low-carb" in (r.cooking_notes or "").lower() or "lower-carb" in (r.cooking_notes or "").lower()]
    elif active_focus == "low_sodium":
        matched = [r for r in pool if "lower-sodium" in (r.cooking_notes or "").lower() or "low-salt" in r.title.lower() or "no added salt" in r.title.lower() or (r.traditional_guna == "satvik")]
    else:
        matched = pool

    if not matched:
        matched = pool

    return {
        "suggested_focus": suggested_focus,
        "active_focus": active_focus,
        "focus_details": focus_meta[active_focus],
        "all_focus_options": [{"key": k, "label": v["label"]} for k, v in focus_meta.items()],
        "cuisines": ["All", "Indian", "Italian", "Mexican", "Chinese"],
        "influencing_factors": factors,
        "is_minor_safe": is_minor,
        "disclaimer": (
            "Educational lifestyle framing inspired by the cuisine & diet-focus taxonomy of your uploaded dataset "
            "(using curated realistic recipes — raw synthetic rows with corrupted nutrient values were excluded). "
            "Not a medical diet prescription."
        ),
        "recommended_recipes": [
            {
                "id": r.id,
                "title": r.title,
                "meal_type": r.meal_type,
                "region": r.region,
                "dietary_type": r.dietary_type,
                "prep_minutes": r.prep_minutes,
                "portion_description": r.portion_description,
                "energy_kcal_per_serving": r.energy_kcal_per_serving,
                "protein_g_per_serving": r.protein_g_per_serving,
                "carbs_g_per_serving": r.carbs_g_per_serving,
                "fat_g_per_serving": r.fat_g_per_serving,
                "cooking_notes": r.cooking_notes,
                "image_url": r.image_url,
                "instructions": r.instructions_json,
                "ingredients": [
                    {"name": i.ingredient_name, "quantity": i.quantity, "unit": i.unit}
                    for i in r.ingredients
                ],
                "allergens": r.allergens_json,
            }
            for r in matched[:12]
        ],
    }


@router.get("/nutrition/traditional-guide")
def get_traditional_food_guide():
    return {
        "disclaimer": (
            "Satvik, Rajsik, and Tamsik are traditional cultural and philosophical classifications from classical Indian texts. "
            "They are NOT clinically established nutrition categories and do not assign moral value to individuals or food choices."
        ),
        "classifications": [
            {
                "name": "Satvik",
                "sanskrit": "सात्विक",
                "traditional_meaning": "Associated traditionally with freshness, mild seasoning, lightness, and calm awareness.",
                "examples": ["Seasonal fresh fruits", "Yellow moong dal & khichdi", "Steamed vegetables & leafy greens", "Whole grains & millets", "Fresh plain curd & soaked almonds"],
                "modern_note": "Often overlaps with minimally processed, fiber-rich whole foods, though balanced protein and fats remain important.",
            },
            {
                "name": "Rajsik",
                "sanskrit": "राजसिक",
                "traditional_meaning": "Associated traditionally with stimulating, sharply spiced, rich, or strongly flavored foods.",
                "examples": ["Strong chai or coffee", "Spicy curries & pickles", "Onion-garlic masala dishes", "Tangy/salty savory snacks"],
                "modern_note": "Whole spiced Indian meals and beverages can fit comfortably within a balanced diet depending on individual tolerance and sodium/sugar levels.",
            },
            {
                "name": "Tamsik",
                "sanskrit": "तामसिक",
                "traditional_meaning": "Associated traditionally with stale, heavily fried, leftover, or overly heavy foods linked with sluggishness.",
                "examples": ["Repeatedly reheated dishes", "Deep-fried fast food", "Ultra-processed packaged snacks", "Excessively heavy late-night meals"],
                "modern_note": "Limiting ultra-processed and stale foods aligns with modern food-safety and preventive nutrition guidance.",
            },
        ],
    }


@router.get("/foods")
def list_foods(
    search: Optional[str] = None,
    category: Optional[str] = None,
    diet: Optional[str] = None,
    guna: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(FoodItem)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter((FoodItem.name.ilike(term)) | (FoodItem.hindi_name.ilike(term)))
    if category:
        q = q.filter(FoodItem.category == category)
    if guna:
        q = q.filter(FoodItem.traditional_guna == guna)
    items = q.order_by(FoodItem.name).all()
    if diet:
        items = [it for it in items if diet in (it.dietary_tags_json or [])]
    return [
        {
            "id": f.id,
            "name": f.name,
            "hindi_name": f.hindi_name,
            "category": f.category,
            "region": f.region,
            "dietary_tags": f.dietary_tags_json,
            "traditional_guna": f.traditional_guna,
            "serving_label": f.serving_label,
            "approx_cost_inr": f.approx_cost_inr,
            "allergens": f.allergens_json,
            "source_reference": f.source_reference,
            "nutrients": {
                "energy_kcal": f.nutrients.energy_kcal,
                "protein_g": f.nutrients.protein_g,
                "carbs_g": f.nutrients.carbs_g,
                "fat_g": f.nutrients.fat_g,
                "fiber_g": f.nutrients.fiber_g,
                "iron_mg": f.nutrients.iron_mg,
                "calcium_mg": f.nutrients.calcium_mg,
            } if f.nutrients else None,
        }
        for f in items
    ]


class RecipeIngredientInput(BaseModel):
    name: str = Field(min_length=1, max_length=140)
    quantity: float = Field(default=1.0, gt=0, le=5000)
    unit: str = Field(default="unit", min_length=1, max_length=40)
    category: str = Field(default="produce", max_length=40)


ALLOWED_PRESET_RECIPE_IMAGES = {
    "/images/wellness-bowl.jpg",
    "/images/healthy-kitchen-thali.jpg",
    "/images/ayurvedic-spices.jpg",
    "/images/hero-wellness.jpg",
    "/images/morning-sunrise.jpg",
    "/images/satvic-green-smoothie.jpg",
    "/images/satvic-cauliflower-soup.jpg",
    "/images/satvic-sprouted-salad.jpg",
    "/images/satvic-veg-momos.jpg",
    "/images/satvic-jowar-nachos.jpg",
    "/images/satvic-coconut-kulfi.jpg",
}


class RecipeCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    meal_type: str = Field(pattern="^(breakfast|mid_morning|lunch|evening_snack|dinner)$")
    dietary_type: str = Field(default="vegetarian", pattern="^(vegetarian|vegan|eggetarian|non_vegetarian|jain)$")
    traditional_guna: Optional[str] = Field(default="satvik", pattern="^(satvik|rajsik|tamsik)$")
    region: str = Field(default="Home Kitchen", min_length=2, max_length=80)
    prep_minutes: int = Field(default=20, ge=1, le=360)
    servings: int = Field(default=2, ge=1, le=20)
    portion_description: str = Field(default="1 bowl", min_length=2, max_length=140)
    approx_cost_inr: Optional[float] = Field(default=None, ge=0, le=10000)
    energy_kcal_per_serving: Optional[float] = Field(default=None, ge=0, le=3000)
    protein_g_per_serving: Optional[float] = Field(default=None, ge=0, le=200)
    carbs_g_per_serving: Optional[float] = Field(default=None, ge=0, le=400)
    fat_g_per_serving: Optional[float] = Field(default=None, ge=0, le=200)
    allergens: list[str] = Field(default_factory=list)
    instructions: list[str] = Field(default_factory=list, min_length=1)
    cooking_notes: Optional[str] = Field(default=None, max_length=500)
    image_url: Optional[str] = Field(default="/images/wellness-bowl.jpg", max_length=300)
    ingredients: list[RecipeIngredientInput] = Field(default_factory=list, min_length=1)


@router.get("/recipes")
def list_recipes(
    search: Optional[str] = None,
    meal_type: Optional[str] = None,
    dietary_type: Optional[str] = None,
    guna: Optional[str] = None,
    saved_only: bool = False,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    q = db.query(Recipe)
    if current_user:
        q = q.filter((Recipe.created_by_user_id.is_(None)) | (Recipe.created_by_user_id == current_user.id))
    else:
        q = q.filter(Recipe.created_by_user_id.is_(None))
    if search:
        q = q.filter(Recipe.title.ilike(f"%{search.strip()}%"))
    if meal_type:
        q = q.filter(Recipe.meal_type == meal_type)
    if dietary_type:
        if dietary_type == "vegetarian":
            q = q.filter(Recipe.dietary_type.in_(["vegetarian", "vegan"]))
        elif dietary_type == "jain":
            q = q.filter(Recipe.dietary_type.in_(["vegetarian", "vegan"]))
        else:
            q = q.filter(Recipe.dietary_type == dietary_type)
    if guna:
        q = q.filter(Recipe.traditional_guna == guna)
    recipes = q.order_by(Recipe.meal_type, Recipe.title).all()

    bookmarked_ids: set[str] = set()
    if current_user:
        bookmarked_ids = {
            b.item_id
            for b in db.query(Bookmark)
            .filter(Bookmark.user_id == current_user.id, Bookmark.item_type == "recipe")
            .all()
        }
    if saved_only:
        recipes = [r for r in recipes if r.id in bookmarked_ids]

    return [
        {
            "id": r.id,
            "title": r.title,
            "meal_type": r.meal_type,
            "dietary_type": r.dietary_type,
            "traditional_guna": r.traditional_guna,
            "region": r.region,
            "prep_minutes": r.prep_minutes,
            "servings": r.servings,
            "portion_description": r.portion_description,
            "approx_cost_inr": r.approx_cost_inr,
            "energy_kcal_per_serving": r.energy_kcal_per_serving,
            "protein_g_per_serving": r.protein_g_per_serving,
            "carbs_g_per_serving": r.carbs_g_per_serving,
            "fat_g_per_serving": r.fat_g_per_serving,
            "allergens": r.allergens_json,
            "instructions": r.instructions_json,
            "cooking_notes": r.cooking_notes,
            "image_url": r.image_url,
            "is_custom": bool(r.created_by_user_id),
            "bookmarked": r.id in bookmarked_ids,
            "nutrition_source": r.nutrition_source,
            "ingredients": [
                {"name": i.ingredient_name, "quantity": i.quantity, "unit": i.unit, "category": i.category}
                for i in r.ingredients
            ],
        }
        for r in recipes
    ]


@router.post("/recipes", status_code=201)
def create_custom_recipe(
    payload: RecipeCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    safe_image = payload.image_url if payload.image_url in ALLOWED_PRESET_RECIPE_IMAGES else "/images/wellness-bowl.jpg"
    clean_steps = [s.strip() for s in payload.instructions if s.strip()]
    if not clean_steps:
        raise HTTPException(status_code=400, detail="Please include at least one method step.")

    recipe = Recipe(
        title=payload.title.strip(),
        meal_type=payload.meal_type,
        dietary_type=payload.dietary_type,
        traditional_guna=payload.traditional_guna,
        region=payload.region.strip() or "Home Kitchen",
        prep_minutes=payload.prep_minutes,
        servings=payload.servings,
        portion_description=payload.portion_description.strip(),
        approx_cost_inr=payload.approx_cost_inr,
        energy_kcal_per_serving=payload.energy_kcal_per_serving,
        protein_g_per_serving=payload.protein_g_per_serving,
        carbs_g_per_serving=payload.carbs_g_per_serving,
        fat_g_per_serving=payload.fat_g_per_serving,
        allergens_json=payload.allergens,
        instructions_json=clean_steps,
        cooking_notes=(payload.cooking_notes or "").strip() or None,
        image_url=safe_image,
        created_by_user_id=current_user.id,
        nutrition_source="User-added household recipe estimate",
    )
    db.add(recipe)
    db.flush()
    for ing in payload.ingredients:
        db.add(
            RecipeIngredient(
                recipe_id=recipe.id,
                ingredient_name=ing.name.strip(),
                quantity=ing.quantity,
                unit=ing.unit.strip(),
                category=ing.category.strip() or "produce",
            )
        )
    db.commit()
    db.refresh(recipe)
    return {
        "id": recipe.id,
        "title": recipe.title,
        "region": recipe.region,
        "image_url": recipe.image_url,
        "is_custom": True,
    }


@router.post("/recipes/{recipe_id}/bookmark")
def toggle_recipe_bookmark(
    recipe_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = (
        db.query(Recipe)
        .filter(
            Recipe.id == recipe_id,
            (Recipe.created_by_user_id.is_(None)) | (Recipe.created_by_user_id == current_user.id),
        )
        .first()
    )
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    existing = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == current_user.id, Bookmark.item_type == "recipe", Bookmark.item_id == recipe.id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"bookmarked": False}
    db.add(Bookmark(user_id=current_user.id, item_type="recipe", item_id=recipe.id))
    db.commit()
    return {"bookmarked": True}


@router.delete("/recipes/{recipe_id}")
def delete_custom_recipe(
    recipe_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id, Recipe.created_by_user_id == current_user.id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Custom recipe not found or cannot be deleted.")
    db.delete(recipe)
    db.commit()
    return {"message": "Custom recipe removed."}


def _serialize_meal_plan(mp: MealPlan) -> dict:
    return {
        "id": mp.id,
        "title": mp.title,
        "week_start_date": str(mp.week_start_date),
        "dietary_preference": mp.dietary_preference,
        "is_active": mp.is_active,
        "items": [
            {
                "id": it.id,
                "day_index": it.day_index,
                "meal_slot": it.meal_slot,
                "completed": it.completed,
                "recipe": {
                    "id": it.recipe.id,
                    "title": it.recipe.title,
                    "prep_minutes": it.recipe.prep_minutes,
                    "dietary_type": it.recipe.dietary_type,
                    "traditional_guna": it.recipe.traditional_guna,
                    "portion_description": it.recipe.portion_description,
                    "approx_cost_inr": it.recipe.approx_cost_inr,
                    "energy_kcal_per_serving": it.recipe.energy_kcal_per_serving,
                    "protein_g_per_serving": it.recipe.protein_g_per_serving,
                    "carbs_g_per_serving": it.recipe.carbs_g_per_serving,
                    "fat_g_per_serving": it.recipe.fat_g_per_serving,
                    "cooking_notes": it.recipe.cooking_notes,
                    "image_url": it.recipe.image_url,
                    "instructions": it.recipe.instructions_json,
                    "ingredients": [
                        {"name": i.ingredient_name, "quantity": i.quantity, "unit": i.unit}
                        for i in it.recipe.ingredients
                    ],
                    "allergens": it.recipe.allergens_json,
                } if it.recipe else None,
            }
            for it in sorted(mp.items, key=lambda x: (x.day_index, x.meal_slot))
        ],
    }


@router.get("/meal-plans")
def get_meal_plans(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plans = db.query(MealPlan).filter(MealPlan.user_id == current_user.id).order_by(MealPlan.created_at.desc()).all()
    return [_serialize_meal_plan(mp) for mp in plans]


@router.post("/meal-plans/generate", status_code=201)
def generate_meal_plan(payload: GenerateMealPlanRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = payload.dietary_preference.lower()
    all_recipes = db.query(Recipe).all()
    if pref == "vegan":
        pool = [r for r in all_recipes if r.dietary_type == "vegan"] or all_recipes
    elif pref in ("vegetarian", "jain"):
        pool = [r for r in all_recipes if r.dietary_type in ("vegetarian", "vegan")] or all_recipes
    else:
        pool = all_recipes

    by_slot: dict[str, list[Recipe]] = {}
    for r in pool:
        by_slot.setdefault(r.meal_type, []).append(r)

    db.query(MealPlan).filter(MealPlan.user_id == current_user.id).update({"is_active": False})
    today = date.today()
    mp = MealPlan(
        user_id=current_user.id,
        title=payload.title.strip(),
        week_start_date=today - timedelta(days=today.weekday()),
        dietary_preference=pref,
        is_active=True,
    )
    db.add(mp)
    db.flush()

    for day_i in range(7):
        for slot in ("breakfast", "mid_morning", "lunch", "evening_snack", "dinner"):
            opts = by_slot.get(slot, pool)
            if not opts:
                continue
            chosen = opts[day_i % len(opts)]
            db.add(MealPlanItem(meal_plan_id=mp.id, day_index=day_i, meal_slot=slot, recipe_id=chosen.id))

    db.commit()
    db.refresh(mp)
    return _serialize_meal_plan(mp)


@router.patch("/meal-plans/items/{item_id}/swap")
def swap_meal_item(item_id: str, payload: SwapMealRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(MealPlanItem).join(MealPlan).filter(
        MealPlanItem.id == item_id, MealPlan.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Meal plan entry not found.")
    recipe = db.query(Recipe).filter(Recipe.id == payload.recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Selected recipe not found.")
    item.recipe_id = recipe.id
    db.commit()
    return {"id": item.id, "recipe_title": recipe.title, "recipe_id": recipe.id}


@router.get("/grocery-lists")
def list_grocery_lists(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lists = db.query(GroceryList).filter(GroceryList.user_id == current_user.id).order_by(GroceryList.created_at.desc()).all()
    return [
        {
            "id": gl.id,
            "title": gl.title,
            "meal_plan_id": gl.meal_plan_id,
            "items": [
                {"id": it.id, "item_name": it.item_name, "quantity_label": it.quantity_label, "category": it.category, "checked": it.checked}
                for it in gl.items
            ],
        }
        for gl in lists
    ]


@router.post("/grocery-lists/from-active-plan", status_code=201)
def generate_grocery_list(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    mp = db.query(MealPlan).filter(MealPlan.user_id == current_user.id, MealPlan.is_active == True).first()  # noqa: E712
    if not mp:
        raise HTTPException(status_code=400, detail="Generate a weekly meal plan first to build a grocery list.")

    agg: dict[str, dict] = {}
    for mp_item in mp.items:
        if not mp_item.recipe:
            continue
        for ing in mp_item.recipe.ingredients:
            key = ing.ingredient_name.lower().strip()
            if key not in agg:
                agg[key] = {"name": ing.ingredient_name, "qty": 0.0, "unit": ing.unit, "category": ing.category}
            agg[key]["qty"] += ing.quantity

    gl = GroceryList(user_id=current_user.id, meal_plan_id=mp.id, title=f"Groceries — {mp.title}")
    db.add(gl)
    db.flush()
    for val in sorted(agg.values(), key=lambda x: (x["category"], x["name"])):
        qty_str = f"{round(val['qty'], 1):g} {val['unit']}"
        db.add(GroceryListItem(grocery_list_id=gl.id, item_name=val["name"], quantity_label=qty_str, category=val["category"]))

    db.commit()
    db.refresh(gl)
    return {
        "id": gl.id,
        "title": gl.title,
        "items": [
            {"id": it.id, "item_name": it.item_name, "quantity_label": it.quantity_label, "category": it.category, "checked": it.checked}
            for it in gl.items
        ],
    }


@router.patch("/grocery-lists/items/{item_id}")
def toggle_grocery_item(item_id: str, payload: GroceryToggleRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    it = db.query(GroceryListItem).join(GroceryList).filter(
        GroceryListItem.id == item_id, GroceryList.user_id == current_user.id
    ).first()
    if not it:
        raise HTTPException(status_code=404, detail="Grocery item not found.")
    it.checked = payload.checked
    db.commit()
    return {"id": it.id, "checked": it.checked}


@router.post("/grocery-lists/{list_id}/items", status_code=201)
def add_grocery_item(list_id: str, payload: CustomGroceryItemRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    gl = db.query(GroceryList).filter(GroceryList.id == list_id, GroceryList.user_id == current_user.id).first()
    if not gl:
        raise HTTPException(status_code=404, detail="Grocery list not found.")
    it = GroceryListItem(grocery_list_id=gl.id, item_name=payload.item_name.strip(), quantity_label=payload.quantity_label, category=payload.category)
    db.add(it)
    db.commit()
    db.refresh(it)
    return {"id": it.id, "item_name": it.item_name, "quantity_label": it.quantity_label, "category": it.category, "checked": it.checked}

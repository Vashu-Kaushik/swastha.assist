"""Idempotent development seed script for Swastha Assist.

IMPORTANT:
- Demo user accounts are explicitly labeled `is_demo=True` with synthetic data only.
- Nutrition figures are approximate household reference estimates aligned with public
  ICMR-NIN Indian Food Composition Tables (IFCT 2017) guidance and marked as such.
- Health Library articles are grounded in WHO / ICMR / NIN / MoHFW guidance concepts
  and honestly marked `review_status="awaiting_clinical_review"`.
- No invented doctors are seeded in the professional directory.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.entities import (
    Allergy,
    Article,
    ArticleSource,
    CommunityComment,
    CommunityPost,
    ConsentRecord,
    Exercise,
    FoodItem,
    FoodNutrient,
    Habit,
    HabitLog,
    HealthJournalEntry,
    HealthMeasurement,
    HealthProfile,
    HydrationLog,
    KnowledgeDocument,
    LessonProgress,
    MealPlan,
    MealPlanItem,
    MedicalCondition,
    Medication,
    MoodLog,
    Notification,
    Questionnaire,
    QuestionnaireQuestion,
    QuestionnaireVersion,
    Recipe,
    RecipeIngredient,
    ReflectionEntry,
    ReminderPreference,
    Routine,
    RoutineActivity,
    RoutineCompletionLog,
    SleepLog,
    User,
    UserPreference,
    UserProfile,
    WellnessGoal,
    WorkoutLog,
    WorkoutProgram,
    WorkoutSession,
    YogaCourse,
    YogaLesson,
)
from app.services.wellness_engine import ROUTINE_TEMPLATES, calculate_duration_minutes


def seed_database(db: Session) -> None:
    _seed_foods_and_recipes(db)
    _seed_workouts_and_yoga(db)
    _seed_questionnaires(db)
    _seed_articles_and_knowledge(db)
    _seed_demo_users(db)
    db.commit()


def _seed_foods_and_recipes(db: Session) -> None:
    _seed_global_cuisine_recipes(db)
    _seed_satvic_inspired_recipes(db)
    if db.query(FoodItem).count() > 0:
        return

    foods = [
        ("Yellow Moong Dal (dry)", "पीली मूंग दाल", "dal_legumes", "Pan-India", ["vegetarian", "vegan", "jain"], "satvik", "100 g dry", 100, 14, [], 347, 24.0, 59.9, 1.2, 8.2, 3.9, 75),
        ("Whole Wheat Atta", "गेहूं का आटा", "roti_millets", "North & West India", ["vegetarian", "vegan", "jain"], "satvik", "100 g dry", 100, 6, ["gluten"], 340, 10.6, 64.2, 1.5, 11.2, 4.1, 31),
        ("Finger Millet (Ragi)", "रागी", "roti_millets", "South & Central India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g dry", 100, 9, [], 320, 7.2, 66.8, 1.9, 11.2, 4.6, 364),
        ("Brown Rice (raw)", "भूरा चावल", "rice_grains", "Pan-India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g dry", 100, 10, [], 354, 7.5, 74.8, 1.2, 4.4, 1.0, 10),
        ("Spinach (Palak)", "पालक", "vegetables", "Pan-India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g fresh", 100, 6, [], 24, 2.1, 2.1, 0.6, 2.4, 2.9, 82),
        ("Bottle Gourd (Lauki)", "लौकी", "vegetables", "Pan-India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g fresh", 100, 4, [], 11, 0.5, 1.7, 0.1, 2.1, 0.3, 15),
        ("Guava (Amrood)", "अमरूद", "fruits", "Pan-India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g", 100, 8, [], 32, 1.4, 5.1, 0.3, 8.6, 0.3, 19),
        ("Plain Curd (Dahi, toned milk)", "दही", "dairy", "Pan-India", ["vegetarian", "jain", "gluten_free"], "satvik", "100 g", 100, 8, ["dairy"], 60, 3.1, 3.0, 4.0, 0.0, 0.2, 149),
        ("Boiled Egg (whole)", "उबला अंडा", "eggs", "Pan-India", ["eggetarian", "non_vegetarian", "gluten_free"], "rajsik", "1 large (50 g)", 50, 8, ["egg"], 78, 6.3, 0.6, 5.3, 0.0, 0.9, 25),
        ("Roasted Chickpeas (Chana)", "भुना चना", "dal_legumes", "Pan-India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g", 100, 12, [], 369, 18.8, 58.0, 5.3, 15.0, 5.5, 58),
        ("Soaked Almonds (Badam)", "बादाम", "nuts_seeds", "Pan-India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "30 g (~23 almonds)", 30, 26, ["tree_nuts"], 183, 5.5, 3.1, 17.5, 3.9, 1.4, 68),
        ("Paneer (fresh cottage cheese)", "पनीर", "dairy", "North India", ["vegetarian", "jain", "gluten_free"], "satvik", "100 g", 100, 42, ["dairy"], 258, 18.3, 1.2, 20.8, 0.0, 0.2, 480),
        ("Steamed Idli", "इडली", "regional_dishes", "South India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "2 medium (100 g)", 100, 15, [], 150, 4.0, 30.0, 1.0, 1.5, 0.8, 22),
        ("Flattened Rice (Poha, raw)", "पोहा", "rice_grains", "West & Central India", ["vegetarian", "vegan", "jain", "gluten_free"], "satvik", "100 g dry", 100, 7, [], 346, 6.6, 77.3, 1.2, 0.7, 20.0, 20),
        ("Grilled Rohu Fish", "रोहू मछली", "meat_fish", "East & Coastal India", ["non_vegetarian", "gluten_free"], "rajsik", "100 g cooked", 100, 45, ["fish"], 120, 19.0, 0.0, 4.5, 0.0, 1.2, 50),
    ]

    for f in foods:
        item = FoodItem(
            name=f[0], hindi_name=f[1], category=f[2], region=f[3], dietary_tags_json=f[4],
            traditional_guna=f[5], serving_label=f[6], serving_grams=f[7], approx_cost_inr=f[8],
            allergens_json=f[9],
        )
        db.add(item)
        db.flush()
        db.add(FoodNutrient(
            food_id=item.id, energy_kcal=f[10], protein_g=f[11], carbs_g=f[12], fat_g=f[13],
            fiber_g=f[14], iron_mg=f[15], calcium_mg=f[16],
        ))

    recipes = [
        ("Vegetable Poha with Peanuts & Lemon", "breakfast", "vegetarian", "satvik", "West & Central India", 18, 2, "1 medium katori (~200 g)", 28, 290, 7.0, 48.0, 8.0, ["peanuts"],
         ["Rinse flattened rice (poha) gently and drain for 5 minutes.", "Temper mustard seeds, curry leaves, and mild green chili in 1 tsp oil.", "Sauté onions (omit for Jain), peas, carrots, and a pinch of turmeric.", "Fold in poha, salt, steamed lightly, and finish with fresh coriander and lemon juice."],
         "Pair with a small bowl of plain curd or a seasonal fruit for balanced breakfast energy.",
         [("Flattened rice (poha)", 1, "cup", "grains"), ("Peanuts", 2, "tbsp", "pantry"), ("Mixed vegetables", 0.5, "cup", "produce"), ("Lemon", 1, "piece", "produce")]),
        ("Moong Dal Chilla with Mint Chutney", "breakfast", "vegetarian", "satvik", "North India", 20, 2, "2 medium savory pancakes", 32, 260, 14.0, 34.0, 6.5, [],
         ["Soak yellow moong dal for 2–3 hours and blend with ginger and cumin into a smooth batter.", "Fold in finely chopped spinach, coriander, and grated carrot.", "Cook thin pancakes on a lightly greased tawa until golden on both sides."],
         "Naturally gluten-free and protein-forward start to the morning.",
         [("Yellow moong dal", 1, "cup", "pulses"), ("Spinach", 0.5, "cup", "produce"), ("Ginger", 1, "inch", "spices"), ("Cumin seeds", 1, "tsp", "spices")]),
        ("Ragi Porridge with Warm Milk & Banana", "breakfast", "vegetarian", "satvik", "South India", 12, 1, "1 large bowl (~300 ml)", 22, 275, 9.0, 46.0, 5.5, ["dairy"],
         ["Whisk ragi flour into cold water until lump-free.", "Simmer gently while stirring for 5–6 minutes until thickened.", "Add warm milk, cardamom pinch, and sliced ripe banana."],
         "A calcium-rich traditional breakfast option across ages.",
         [("Ragi flour", 3, "tbsp", "grains"), ("Milk (toned)", 1, "cup", "dairy"), ("Banana", 1, "medium", "produce"), ("Green cardamom", 1, "pod", "spices")]),
        ("Seasonal Guava & Roasted Chana Bowl", "mid_morning", "vegan", "satvik", "Pan-India", 5, 1, "1 fruit + 30 g chana", 18, 165, 7.0, 28.0, 2.5, [],
         ["Wash and slice fresh guava.", "Serve alongside a handful of unsalted roasted chickpeas."],
         "Simple, fiber-rich, budget-friendly mid-morning snack that keeps energy steady.",
         [("Guava", 1, "medium", "produce"), ("Roasted chana", 30, "g", "pulses")]),
        ("Balanced Indian Dal, Phulka & Sabzi Thali", "lunch", "vegetarian", "satvik", "Pan-India", 35, 2, "1 katori dal + 2 phulka + 1 katori sabzi + salad", 55, 480, 18.0, 72.0, 11.0, ["gluten", "dairy"],
         ["Pressure-cook yellow moong or toor dal with turmeric and salt; temper lightly with cumin and ghee.", "Cook seasonal greens or bottle gourd sabzi with minimal oil and fresh coriander.", "Serve with two whole wheat phulkas, plain curd, and cucumber-carrot salad."],
         "Fill half the plate visually with vegetables and salad for everyday balance.",
         [("Yellow moong dal", 0.75, "cup", "pulses"), ("Whole wheat atta", 1, "cup", "grains"), ("Seasonal vegetables", 2, "cup", "produce"), ("Plain curd", 1, "cup", "dairy")]),
        ("Vegetable Khichdi with Lauki & Ghee", "lunch", "vegetarian", "satvik", "Pan-India", 25, 2, "1 large bowl (~320 g)", 38, 360, 12.0, 58.0, 8.0, ["dairy"],
         ["Rinse equal parts rice and yellow moong dal.", "Pressure-cook with diced bottle gourd, carrots, turmeric, ginger, and 3.5× water.", "Finish with a teaspoon of cumin-tempered ghee and serve warm with curd."],
         "Gentle on digestion and easy to prepare during busy workdays or recovery.",
         [("Rice", 0.5, "cup", "grains"), ("Yellow moong dal", 0.5, "cup", "pulses"), ("Bottle gourd (lauki)", 1, "cup", "produce"), ("Cumin seeds", 1, "tsp", "spices")]),
        ("Sprouted Moong & Cucumber Salad", "evening_snack", "vegan", "satvik", "Pan-India", 10, 2, "1 medium bowl (~180 g)", 20, 140, 8.5, 22.0, 1.5, [],
         ["Lightly steam sprouted moong dal for 3 minutes if preferred for easier digestion.", "Toss with diced cucumber, tomato, lemon juice, and roasted cumin powder."],
         "Light, hydrating late-afternoon snack without excess oil or refined sugar.",
         [("Sprouted moong", 1, "cup", "pulses"), ("Cucumber", 1, "medium", "produce"), ("Tomato", 1, "medium", "produce"), ("Lemon", 0.5, "piece", "produce")]),
        ("Warm Turmeric Spiced Makhana (Fox Nuts)", "evening_snack", "vegetarian", "satvik", "North & East India", 8, 2, "1 large cup (~30 g)", 25, 130, 3.5, 19.0, 4.0, ["dairy"],
         ["Dry-roast lotus seeds (makhana) on low heat until crisp.", "Toss with ½ tsp ghee, pinch of turmeric, black pepper, and rock salt."],
         "A crunchy alternative to deep-fried evening snacks.",
         [("Makhana", 2, "cup", "pantry"), ("Ghee", 0.5, "tsp", "dairy"), ("Turmeric powder", 0.25, "tsp", "spices")]),
        ("Light Palak Paneer with Jowar Roti", "dinner", "vegetarian", "satvik", "North & West India", 30, 2, "1 katori palak paneer + 2 small jowar rotis", 68, 430, 20.0, 44.0, 18.0, ["dairy"],
         ["Blanch fresh spinach briefly and blend with ginger and mild green chili.", "Simmer gently with cumin and cubed fresh paneer (avoid heavy cream).", "Serve warm alongside two sorghum (jowar) rotis."],
         "Keeping dinner warm, lightly spiced, and finished 2–3 hours before sleep supports comfort.",
         [("Spinach (palak)", 2, "cup", "produce"), ("Paneer", 150, "g", "dairy"), ("Jowar flour", 1, "cup", "grains"), ("Ginger", 1, "inch", "spices")]),
        ("Moong Dal & Vegetable Soup with Steamed Idli", "dinner", "vegan", "satvik", "South India", 25, 2, "1 bowl soup + 2 small idlis", 35, 310, 11.0, 52.0, 5.0, [],
         ["Simmer washed moong dal with carrots, beans, turmeric, and black pepper until soft.", "Blend coarsely for a comforting clear-to-creamy vegetable soup.", "Serve alongside 2 lightly steamed rice-dal idlis."],
         "An easy, light weeknight dinner grounded in fermented + legume staples.",
         [("Yellow moong dal", 0.5, "cup", "pulses"), ("Carrots", 1, "medium", "produce"), ("Idli batter", 1, "cup", "grains")]),
        ("Masala Oats & Vegetable Upma", "breakfast", "vegan", "rajsik", "Pan-India", 15, 2, "1 warm bowl", 26, 250, 7.5, 42.0, 5.5, ["gluten"],
         ["Dry-roast rolled oats for 3 minutes and set aside.", "Temper mustard seeds, curry leaves, green chili, and sauté diced beans and peas.", "Add hot water, oats, and simmer until fluffy."],
         "Example of mildly stimulating spiced (rajsik-leaning) breakfast — practical and quick.",
         [("Rolled oats", 1, "cup", "grains"), ("Green peas", 0.25, "cup", "produce"), ("Mustard seeds", 0.5, "tsp", "spices")]),
        ("Egg Curry with Brown Rice & Salad", "lunch", "eggetarian", "rajsik", "Pan-India", 30, 2, "2 boiled eggs + 1 cup cooked brown rice", 52, 460, 19.0, 52.0, 17.0, ["egg"],
         ["Boil and peel eggs.", "Simmer tomato, onion, ginger, turmeric, and coriander powder into a light gravy.", "Serve over steamed brown rice with cucumber salad."],
         "Balanced complete-protein meal for active adults who include eggs.",
         [("Eggs", 4, "pieces", "eggs"), ("Brown rice", 1, "cup", "grains"), ("Tomatoes", 2, "medium", "produce")]),
    ]

    for r in recipes:
        recipe = Recipe(
            title=r[0], meal_type=r[1], dietary_type=r[2], traditional_guna=r[3], region=r[4],
            prep_minutes=r[5], servings=r[6], portion_description=r[7], approx_cost_inr=r[8],
            energy_kcal_per_serving=r[9], protein_g_per_serving=r[10], carbs_g_per_serving=r[11],
            fat_g_per_serving=r[12], allergens_json=r[13], instructions_json=r[14], cooking_notes=r[15],
        )
        db.add(recipe)
        db.flush()
        for ing in r[16]:
            db.add(RecipeIngredient(
                recipe_id=recipe.id, ingredient_name=ing[0], quantity=ing[1], unit=ing[2], category=ing[3]
            ))


def _seed_global_cuisine_recipes(db: Session) -> None:
    """Idempotently add realistic Indian-friendly recipes across the 4 cuisines & 3 focus patterns
    inspired by the taxonomy in rag_ready_chunks.txt (using realistic household estimates, NOT
    corrupted synthetic numbers).
    """
    global_recipes = [
        # --- ITALIAN (Home-Kitchen Adapted) ---
        ("Whole-Wheat Tomato Basil Pasta with Paneer", "dinner", "vegetarian", "satvik", "Italian", 22, 2, "1 medium bowl (~260 g)", 65, 390, 17.0, 52.0, 12.0, ["gluten", "dairy"],
         ["Boil whole-wheat penne until tender.", "Sauté garlic, ripe tomatoes, oregano, and basil in 1 tsp olive oil.", "Toss in lightly cubed fresh paneer and cooked pasta with minimal salt."],
         "Balanced Italian-style dinner pairing complex grain carbs with fresh dairy protein.",
         [("Whole-wheat pasta", 1, "cup", "grains"), ("Tomatoes", 3, "medium", "produce"), ("Paneer", 100, "g", "dairy")]),
        ("Herb Chickpea & Grilled Zucchini Bowl", "lunch", "vegan", "satvik", "Italian", 18, 2, "1 hearty bowl", 55, 295, 13.0, 34.0, 11.0, [],
         ["Grill sliced zucchini, bell peppers, and cherry tomatoes lightly in 1 tsp olive oil and Italian herbs.", "Toss with boiled chickpeas, lemon zest, and fresh parsley/coriander."],
         "Lower-carb & fiber-rich Mediterranean/Italian-inspired lunch option.",
         [("Boiled chickpeas", 1, "cup", "pulses"), ("Zucchini", 1, "medium", "produce"), ("Bell pepper", 1, "medium", "produce")]),
        ("Low-Salt Roasted Garlic Vegetable & Bean Soup", "dinner", "vegan", "satvik", "Italian", 25, 2, "1 large warm bowl", 40, 210, 9.5, 31.0, 4.5, [],
         ["Simmer white beans (or lobia), carrots, celery/coriander stems, roasted garlic, and tomato puree with herbs instead of excess salt.", "Finish with freshly cracked black pepper and a drizzle of olive oil."],
         "Lower-sodium comfort bowl relying on garlic, tomato, and herbs for flavor.",
         [("White beans / lobia", 0.75, "cup", "pulses"), ("Carrots", 2, "medium", "produce"), ("Garlic", 4, "cloves", "spices")]),

        # --- MEXICAN (Home-Kitchen Adapted) ---
        ("Rajma, Sweet Corn & Whole-Wheat Roti Bowl", "lunch", "vegan", "satvik", "Mexican", 20, 2, "1 loaded bowl + 1 soft roti", 52, 385, 15.0, 58.0, 8.5, ["gluten"],
         ["Warm boiled rajma (kidney beans) with roasted cumin, paprika/mild chili, tomato, and boiled sweet corn.", "Serve over shredded cabbage/lettuce with fresh salsa and 1 warm whole-wheat roti."],
         "Balanced Mexican-inspired bowl built effortlessly from Indian pantry staples.",
         [("Boiled rajma", 1, "cup", "pulses"), ("Sweet corn", 0.5, "cup", "produce"), ("Tomato", 1, "medium", "produce")]),
        ("Cucumber, Sprouted Bean & Lemon Salsa Bowl", "evening_snack", "vegan", "satvik", "Mexican", 12, 2, "1 medium bowl", 35, 195, 10.0, 24.0, 6.0, [],
         ["Dice cucumber, tomato, capsicum, and optional avocado finely.", "Fold in lightly steamed black chana or sprouted beans, fresh lime juice, cumin, and coriander."],
         "Lower-carb, refreshing snack rich in fiber and plant protein.",
         [("Sprouted beans", 1, "cup", "pulses"), ("Cucumber", 1, "medium", "produce"), ("Lime", 1, "piece", "produce")]),
        ("Herb-Lime Roasted Black Chana Salad (No Added Salt)", "lunch", "vegan", "satvik", "Mexican", 15, 2, "1 bright bowl", 38, 250, 12.5, 36.0, 5.5, [],
         ["Toss cooked black chana with bell peppers, roasted cumin, lime juice, fresh mint, and coriander.", "Skip table salt — rely on bright citrus and toasted spice aroma."],
         "Lower-sodium Mexican-style salad inspired by classic fresh pico de gallo.",
         [("Black chana", 1, "cup", "pulses"), ("Capsicum", 1, "medium", "produce"), ("Lime", 1, "piece", "produce")]),

        # --- CHINESE (Light Home-Wok Style) ---
        ("Light Vegetable & Tofu Stir-Fry with Brown Rice", "dinner", "vegan", "rajsik", "Chinese", 20, 2, "1 bowl stir-fry + ½ cup cooked rice", 60, 340, 14.0, 46.0, 10.5, ["soy"],
         ["Stir-fry broccoli, carrots, capsicum, and firm tofu cubes quickly in 1.5 tsp oil with fresh ginger and garlic.", "Season lightly with a splash of low-sodium soy sauce and sesame seeds; serve with brown rice."],
         "Balanced home-style Chinese meal keeping oil and sodium modest.",
         [("Firm tofu", 150, "g", "pantry"), ("Broccoli & carrots", 2, "cup", "produce"), ("Brown rice", 0.5, "cup", "grains")]),
        ("Cabbage, Bell Pepper & Paneer Wok Toss", "dinner", "vegetarian", "rajsik", "Chinese", 15, 2, "1 generous plate", 58, 265, 16.0, 14.0, 15.5, ["dairy"],
         ["Flash-sauté shredded cabbage, sliced bell peppers, spring onion greens, and paneer strips on high heat.", "Finish with grated ginger, cracked black pepper, and rice vinegar or lemon."],
         "Lower-carb wok dinner without refined noodles or cornstarch-heavy sauces.",
         [("Cabbage", 2, "cup", "produce"), ("Bell peppers", 1, "medium", "produce"), ("Paneer", 120, "g", "dairy")]),
        ("Clear Ginger-Garlic Vegetable Soup (Low Sodium)", "evening_snack", "vegan", "satvik", "Chinese", 18, 2, "1 steaming bowl", 30, 120, 4.5, 18.0, 3.0, [],
         ["Simmer fresh ginger slices, garlic, cabbage, carrots, and green beans in water with a dash of black pepper and white vinegar.", "Avoid packaged soup mixes and excess soy sauce to keep sodium gentle."],
         "Lower-sodium savory evening broth using natural aromatics instead of high-salt packets.",
         [("Mixed vegetables", 1.5, "cup", "produce"), ("Ginger", 1, "inch", "spices"), ("Garlic", 3, "cloves", "spices")]),
    ]

    for r in global_recipes:
        if db.query(Recipe).filter(Recipe.title == r[0]).first():
            continue
        recipe = Recipe(
            title=r[0], meal_type=r[1], dietary_type=r[2], traditional_guna=r[3], region=r[4],
            prep_minutes=r[5], servings=r[6], portion_description=r[7], approx_cost_inr=r[8],
            energy_kcal_per_serving=r[9], protein_g_per_serving=r[10], carbs_g_per_serving=r[11],
            fat_g_per_serving=r[12], allergens_json=r[13], instructions_json=r[14], cooking_notes=r[15],
            nutrition_source="Curated household estimate (not raw synthetic dataset values)",
        )
        db.add(recipe)
        db.flush()
        for ing in r[16]:
            db.add(RecipeIngredient(
                recipe_id=recipe.id, ingredient_name=ing[0], quantity=ing[1], unit=ing[2], category=ing[3]
            ))


def _seed_satvic_inspired_recipes(db: Session) -> None:
    """Idempotently add 6 original Satvic-inspired whole-food recipes (oil-free, dairy-free,
    refined-sugar-free) across the broad category structure of Satvic Food Book 2:
    Juices & Smoothies, Soups, Salads, Reinvented Comfort Snacks, and Natural Desserts.
    Original Swastha Assist copy — does NOT reproduce copyrighted book text verbatim.
    """
    satvic_recipes = [
        (
            "Emerald Spinach, Cucumber & Mint Smoothie",
            "mid_morning", "vegan", "satvik", "Satvic Kitchen", 8, 1, "1 tall glass (~320 ml)", 35,
            135, 3.5, 29.0, 1.0, [],
            [
                "Wash fresh baby spinach leaves, cucumber, green apple, and mint sprigs thoroughly.",
                "Blend with chilled water and a squeeze of fresh lime until velvety smooth.",
                "Serve immediately without straining so natural dietary fiber stays intact.",
            ],
            "Whole-food green blend — oil-free, dairy-free, no added sugar (Satvic-inspired).",
            "/images/satvic-green-smoothie.jpg",
            [("Fresh spinach", 1, "cup", "produce"), ("Cucumber", 0.5, "medium", "produce"), ("Green apple", 1, "small", "produce"), ("Fresh mint", 8, "leaves", "produce"), ("Lime juice", 1, "tsp", "produce")],
        ),
        (
            "Roasted Cauliflower & Turmeric Coconut Soup",
            "dinner", "vegan", "satvik", "Satvic Kitchen", 28, 2, "1 warm bowl (~300 ml)", 48,
            195, 5.5, 19.0, 11.5, [],
            [
                "Steam or dry-roast cauliflower florets with ginger and turmeric until tender and lightly golden.",
                "Blend smoothly with thin homemade coconut milk and warm water.",
                "Simmer gently for 4 minutes, finish with freshly cracked black pepper, coriander, and rock salt to taste.",
            ],
            "Comforting, naturally creamy dairy-free & oil-free evening soup (Satvic-inspired).",
            "/images/satvic-cauliflower-soup.jpg",
            [("Cauliflower florets", 2, "cup", "produce"), ("Homemade coconut milk", 0.75, "cup", "pantry"), ("Fresh ginger", 1, "inch", "spices"), ("Turmeric powder", 0.5, "tsp", "spices")],
        ),
        (
            "Rainbow Sprouted Moong & Cashew-Herb Salad",
            "lunch", "vegan", "satvik", "Satvic Kitchen", 15, 2, "1 generous bowl (~280 g)", 45,
            245, 10.5, 32.0, 8.5, ["tree_nuts"],
            [
                "Combine freshly sprouted moong dal, diced orange capsicum, shredded purple cabbage, cucumber ribbons, and pomegranate arils.",
                "Blend soaked cashews, fresh coriander, lemon juice, roasted cumin, and a splash of water into a silky oil-free dressing.",
                "Toss gently just before serving so vegetables remain crisp.",
            ],
            "Raw vibrant bowl with zero refined oil or mayonnaise (Satvic-inspired).",
            "/images/satvic-sprouted-salad.jpg",
            [("Sprouted moong", 1.5, "cup", "pulses"), ("Pomegranate arils", 0.5, "cup", "produce"), ("Bell pepper & cabbage", 1.5, "cup", "produce"), ("Soaked cashews", 2, "tbsp", "nuts")],
        ),
        (
            "Whole-Wheat Steamed Vegetable Momos & Tomato Chutney",
            "evening_snack", "vegan", "satvik", "Satvic Kitchen", 35, 2, "6 steamed momos + chutney", 42,
            235, 7.5, 44.0, 2.5, ["gluten"],
            [
                "Knead whole-wheat atta with warm water into a soft dough; rest 15 minutes.",
                "Toss finely grated cabbage, carrot, spring onion, ginger, and black pepper — skip oil frying.",
                "Shape small pleated dumplings and steam for 10–12 minutes until glossy and tender.",
                "Blend fire-roasted tomatoes, garlic, mild chili, and fresh coriander for a bright oil-free chutney.",
            ],
            "Reinvented street-food favorite using whole grain flour & steam instead of refined flour/oil (Satvic-inspired).",
            "/images/satvic-veg-momos.jpg",
            [("Whole-wheat atta", 1, "cup", "grains"), ("Grated cabbage & carrot", 2, "cup", "produce"), ("Ripe tomatoes", 2, "medium", "produce"), ("Fresh coriander", 0.25, "cup", "produce")],
        ),
        (
            "Baked Jowar Nachos with Fresh Bean & Mango Salsa",
            "evening_snack", "vegan", "satvik", "Satvic Kitchen", 25, 2, "1 sharing plate (~12 crisp chips + salsa)", 50,
            270, 9.0, 48.0, 4.5, [],
            [
                "Mix jowar (sorghum) flour with warm water, cumin, turmeric, and a pinch of rock salt; roll thinly and cut into triangles.",
                "Bake at 180°C for 12–14 minutes until crisp — no deep frying needed.",
                "Serve beside fresh salsa of diced mango, tomato, boiled black beans, sweet corn, lime, and coriander.",
            ],
            "Naturally gluten-free, baked party comfort snack with zero packaged cheese sauce (Satvic-inspired).",
            "/images/satvic-jowar-nachos.jpg",
            [("Jowar flour", 1, "cup", "grains"), ("Boiled black beans / rajma", 0.75, "cup", "pulses"), ("Ripe mango & tomato", 1, "cup", "produce"), ("Lime", 1, "piece", "produce")],
        ),
        (
            "Creamy Coconut, Date & Cardamom Kulfi",
            "mid_morning", "vegan", "satvik", "Satvic Kitchen", 15, 3, "1 chilled kulfi pop", 40,
            185, 3.0, 22.0, 10.5, ["tree_nuts"],
            [
                "Soak soft seedless dates in warm water for 10 minutes.",
                "Blend soaked dates, thick coconut milk, a handful of soaked almonds, green cardamom seeds, and saffron strands until thick and creamy.",
                "Pour into kulfi moulds, top with crushed pistachios and dried rose petals, and freeze 6 hours.",
            ],
            "Naturally sweetened celebration dessert — zero dairy, zero refined white sugar (Satvic-inspired).",
            "/images/satvic-coconut-kulfi.jpg",
            [("Thick coconut milk", 1, "cup", "pantry"), ("Soft seedless dates", 8, "pieces", "fruits"), ("Soaked almonds", 2, "tbsp", "nuts"), ("Cardamom & saffron", 1, "pinch", "spices")],
        ),
        (
            "Moong Dal & Spinach Savory Chilla",
            "breakfast", "vegan", "satvik", "Satvic Kitchen", 20, 2, "2 warm chillas + mint chutney", 36,
            240, 12.5, 34.0, 4.0, [],
            [
                "Soak split yellow or whole green moong dal for 3 hours, then blend smoothly with ginger, green chili, cumin, and a handful of spinach.",
                "Spread a thin layer on a hot seasoned cast-iron tawa; cook covered on medium heat until crisp on the edges without deep oil.",
                "Flip gently for 1 minute and serve warm with fresh coriander-mint chutney.",
            ],
            "High-protein plant-based morning pancake — oil-free or lightly brushed (Satvic-inspired).",
            "/images/healthy-kitchen-thali.jpg",
            [("Moong dal (soaked)", 1, "cup", "pulses"), ("Fresh spinach", 1, "cup", "produce"), ("Ginger & cumin", 1, "tsp", "spices"), ("Mint chutney", 2, "tbsp", "produce")],
        ),
        (
            "Ragi & Ripe Banana No-Sugar Pancakes",
            "breakfast", "vegan", "satvik", "Satvic Kitchen", 15, 2, "3 soft mini pancakes", 34,
            255, 5.5, 48.0, 4.5, [],
            [
                "Mash 1 ripe banana thoroughly with a pinch of cardamom and cinnamon.",
                "Whisk in ragi (finger millet) flour, plant milk or water, and 1 tsp ground flaxseed until pourable.",
                "Cook small rounds on a warm non-stick or cast-iron pan for 2 minutes per side; top with sliced fruit instead of syrup.",
            ],
            "Calcium-rich millet breakfast sweetened naturally with ripe banana — zero refined sugar (Satvic-inspired).",
            "/images/morning-sunrise.jpg",
            [("Ragi flour", 0.75, "cup", "grains"), ("Ripe banana", 1, "large", "fruits"), ("Ground flaxseed", 1, "tsp", "pantry"), ("Cardamom powder", 0.25, "tsp", "spices")],
        ),
        (
            "Lauki (Bottle Gourd) & Fresh Mint Cooling Juice",
            "mid_morning", "vegan", "satvik", "Satvic Kitchen", 10, 1, "1 tall glass (~300 ml)", 22,
            65, 2.0, 14.0, 0.3, [],
            [
                "Peel and taste a tiny raw piece of lauki first — discard immediately if it tastes bitter.",
                "Blend sweet, tender lauki chunks with fresh mint leaves, a slice of ginger, and water; optionally leave unstrained or lightly strained.",
                "Add fresh lime juice and roasted cumin; drink right away.",
            ],
            "Light hydrating morning drink. Safety note: always taste lauki before juicing and never consume bitter bottle gourd.",
            "/images/satvic-green-smoothie.jpg",
            [("Sweet bottle gourd (lauki)", 1.5, "cup", "produce"), ("Fresh mint", 8, "leaves", "produce"), ("Fresh ginger", 0.5, "inch", "spices"), ("Lime juice", 1, "tsp", "produce")],
        ),
        (
            "Steamed Sweet Potato & Roasted Peanut Chaat",
            "evening_snack", "vegan", "satvik", "Satvic Kitchen", 20, 2, "1 warm bowl", 32,
            245, 7.5, 38.0, 7.5, ["peanuts"],
            [
                "Steam diced sweet potato until fork-tender, keeping skin on for extra dietary fiber.",
                "Toss while warm with dry-roasted peanuts, diced cucumber, pomegranate arils, fresh coriander, roasted cumin, and lime juice.",
                "Skip heavy chutneys and packaged sev for a clean, energizing evening bowl.",
            ],
            "Fiber-rich, naturally sweet-and-tangy snack replacing fried evening chaat (Satvic-inspired).",
            "/images/wellness-bowl.jpg",
            [("Sweet potato (shakarkandi)", 2, "medium", "produce"), ("Dry-roasted peanuts", 2, "tbsp", "nuts"), ("Pomegranate arils", 0.25, "cup", "produce"), ("Lime & cumin", 1, "tsp", "spices")],
        ),
    ]

    for r in satvic_recipes:
        existing = db.query(Recipe).filter(Recipe.title == r[0]).first()
        if existing:
            existing.image_url = r[16]
            existing.cooking_notes = r[15]
            continue
        recipe = Recipe(
            title=r[0], meal_type=r[1], dietary_type=r[2], traditional_guna=r[3], region=r[4],
            prep_minutes=r[5], servings=r[6], portion_description=r[7], approx_cost_inr=r[8],
            energy_kcal_per_serving=r[9], protein_g_per_serving=r[10], carbs_g_per_serving=r[11],
            fat_g_per_serving=r[12], allergens_json=r[13], instructions_json=r[14],
            cooking_notes=r[15],
            image_url=r[16],
            nutrition_source="Original Swastha Assist Satvic-inspired household estimate (not copied from paid book)",
        )
        db.add(recipe)
        db.flush()
        for ing in r[17]:
            db.add(RecipeIngredient(
                recipe_id=recipe.id, ingredient_name=ing[0], quantity=ing[1], unit=ing[2], category=ing[3]
            ))


def _seed_workouts_and_yoga(db: Session) -> None:
    if db.query(WorkoutProgram).count() > 0:
        return

    programs = [
        ("Gentle Daily Mobility & Walking", "senior_friendly", "beginner", 20, "None (optional sturdy chair)",
         "Low-impact joint mobility and indoor/outdoor walking progression for beginners and older adults.",
         "Move slowly within a comfortable range. Stop immediately if you feel dizziness, sharp pain, or chest discomfort.",
         [("Day 1 — Joint Warm-Up & Posture Walk", 1, 20, [
             ("Seated Shoulder Rolls", 2, "10 rolls each way", 30, "Sit tall, lift shoulders slowly toward ears, roll back and down.", "Standing version near a wall", "Keep neck relaxed."),
             ("Ankle Circles", 2, "10 each foot", 20, "Lift one foot slightly and trace gentle circles in both directions.", "Supported heel-toe raises", "Hold chair armrest for balance."),
             ("Brisk Comfortable Walk", 1, "12 minutes", 0, "Walk at a steady conversational pace on flat ground.", "Marching in place indoors", "Wear supportive footwear."),
         ])]),
        ("Home Strength Foundations", "strength", "beginner", 25, "Bodyweight / Mat",
         "Practical full-body bodyweight movements to build everyday strength at home without gym machines.",
         "Maintain steady breathing — never hold your breath during effort. Rest longer whenever needed.",
         [("Day 1 — Full Body Basics", 1, 25, [
             ("Wall or Incline Push-Ups", 2, "8–10 reps", 45, "Hands shoulder-width on a wall or sturdy table; lower chest with control.", "Knee push-ups on mat", "Keep wrists neutral and core braced."),
             ("Chair-Assisted Squats", 3, "10 reps", 45, "Stand in front of a sturdy chair, sit back gently until touching seat, stand smoothly.", "Partial mini-squats", "Stop if knees experience sharp pain."),
             ("Glute Bridge", 2, "12 reps", 40, "Lie on back with knees bent, lift hips smoothly without arching lower back.", "Seated hip marches", "Avoid pushing into neck."),
             ("Dead Bug (Slow)", 2, "8 per side", 40, "Lower opposite arm and leg slowly while keeping lower back gently resting on mat.", "Seated knee lifts", "Move deliberately."),
         ])]),
        ("Desk Reset: Mobility & Core", "mobility", "intermediate", 30, "Mat",
         "Designed for professionals and students who spend long hours seated at desks or screens.",
         "Warm up gently before deeper stretches and avoid bouncing at end ranges.",
         [("Day 1 — Spine & Hip Opening", 1, 30, [
             ("Cat-Cow Flow", 2, "10 slow cycles", 30, "Alternate gentle spinal flexion and extension synced with inhale and exhale.", "Seated spinal wave", "Pad knees if sensitive."),
             ("World's Greatest Stretch", 2, "6 per side", 45, "From a lunge, rotate upper torso toward the front knee slowly.", "Half-kneeling torso twist", "Keep front knee stacked over ankle."),
             ("Forearm Plank Hold", 3, "30 seconds", 45, "Maintain a straight line from shoulders to heels without sagging hips.", "Incline plank on desk", "Breathe steadily."),
         ])]),
        ("Progressive Strength & Conditioning", "home_workout", "advanced", 40, "Mat / Optional dumbbells",
         "Structured higher-effort circuit for experienced movers seeking endurance and functional strength.",
         "Use controlled tempo rather than speed. Skip high-impact options if recovering from joint injuries.",
         [("Day 1 — Strength Circuit", 1, 40, [
             ("Tempo Push-Ups (3s lower)", 3, "12 reps", 60, "Lower chest over 3 seconds, pause briefly, press up steadily.", "Standard push-ups", "Stop before form breaks."),
             ("Reverse Lunges", 3, "10 per leg", 60, "Step back softly, lower back knee comfortably, drive through front heel.", "Split squats", "Maintain upright chest."),
             ("Side Plank Holds", 3, "35s per side", 45, "Align elbow beneath shoulder and keep hips lifted.", "Knee-supported side plank", "Avoid shoulder shrug."),
         ])]),
    ]

    for p in programs:
        wp = WorkoutProgram(
            title=p[0], category=p[1], level=p[2], duration_minutes=p[3],
            equipment_needed=p[4], description=p[5], safety_notes=p[6],
        )
        db.add(wp)
        db.flush()
        for sess in p[7]:
            ws = WorkoutSession(program_id=wp.id, title=sess[0], day_number=sess[1], duration_minutes=sess[2])
            db.add(ws)
            db.flush()
            for idx, ex in enumerate(sess[3]):
                db.add(Exercise(
                    session_id=ws.id, name=ex[0], sets=ex[1], reps_or_duration=ex[2],
                    rest_seconds=ex[3], instructions=ex[4], alternative=ex[5],
                    safety_precaution=ex[6], sort_order=idx,
                ))

    courses = [
        ("7-Day Morning Yoga Foundations", "morning_yoga", "beginner", 3,
         "A calm introduction to traditional yogic postures, mindful breath, and steady morning alignment.",
         "Practice on an empty or light stomach. Yoga supports flexibility and calm — it is not a medical cure.",
         [
             (1, "Mountain Pose & Breath Awareness", "Tadasana", "beginner", 10,
              ["Stand barefoot with feet hip-width apart and weight evenly distributed.", "Lengthen the spine softly and relax the shoulders away from the ears.", "Take 8 slow, natural nasal breaths noticing ground contact."],
              "Widen stance slightly if balance feels unsteady.", "Severe vertigo without wall support."),
             (2, "Cat–Cow Spinal Flow", "Marjaryasana–Bitilasana", "beginner", 12,
              ["Come to hands and knees with wrists under shoulders and knees under hips.", "Inhale: soften belly, lift gaze gently. Exhale: round spine softly.", "Repeat for 8–10 unhurried cycles."],
              "Place a folded towel beneath knees.", "Acute wrist injury (use fists or forearms)."),
             (3, "Child's Pose & Gentle Rest", "Balasana", "beginner", 10,
              ["Kneel comfortably, draw hips back toward heels, rest forehead on mat or folded hands.", "Breathe calmly into the back ribs for 1–2 minutes."],
              "Place a cushion between thighs and calves if knees feel tight.", "Advanced knee injury or late-stage pregnancy (use wide-knee bolster)."),
         ]),
        ("Accessible Chair Yoga & Gentle Breath", "chair_yoga", "beginner", 3,
         "Seated mobility and breathing practices suitable for senior citizens, desk workers, and limited mobility.",
         "Use a sturdy armless chair on a non-slip floor without wheels.",
         [
             (1, "Seated Neck & Shoulder Release", "Griva Sanchalana", "beginner", 8,
              ["Sit upright with feet flat on the floor.", "Gently tilt ear toward shoulder without shrugging, pause 3 breaths, switch sides."],
              "Move slowly; never force range of motion.", "Recent cervical spine trauma — consult a physiotherapist."),
             (2, "Seated Gentle Twist", "Parivrtta Sukhasana", "beginner", 10,
              ["Sit tall, inhale to lengthen spine.", "Exhale to turn ribs gently right, resting left hand on outer thigh.", "Hold 4 calm breaths, return to center, switch sides."],
              "Twist from mid-back rather than pulling the neck.", "Acute spinal disc herniation without clinical guidance."),
             (3, "Alternate Nostril Breathing (Gentle)", "Anulom Vilom", "beginner", 8,
              ["Rest right thumb lightly near right nostril and ring finger near left.", "Inhale gently through left, exhale softly through right, without breath holding.", "Continue 5 slow rounds comfortably."],
              "Keep breath effortless and quiet; stop if dizzy.", "Avoid breath retention (kumbhaka) in uncontrolled hypertension or pregnancy."),
         ]),
        ("Intermediate Balance & Sun Salutation", "intermediate_yoga", "intermediate", 2,
         "Build steady rhythm, core awareness, and balance through classic sequences.",
         "Warm up wrists and hamstrings beforehand. Modify knees or elbows as needed.",
         [
             (1, "Sun Salutation Sequence (Slow)", "Surya Namaskar", "intermediate", 18,
              ["Flow gently through Mountain, Raised Arms, Fold, Lunge, Plank, Cobra/Sphinx, Downward Dog, and return.", "Complete 3–5 mindful rounds matching breath to movement."],
              "Drop knees to mat during plank/transition.", "Uncontrolled blood pressure, acute lower-back pain, or severe wrist strain."),
             (2, "Tree Pose Balance", "Vrksasana", "intermediate", 12,
              ["Root down through one foot and rest the opposite sole gently on ankle or calf (never directly against the knee joint).", "Fix gaze on a steady point ahead and breathe for 5–6 cycles."],
              "Keep fingertips resting lightly on a wall or chair.", "Severe vertigo or ankle instability."),
         ]),
    ]

    for c in courses:
        yc = YogaCourse(
            title=c[0], category=c[1], level=c[2], total_days=c[3],
            description=c[4], safety_notice=c[5],
        )
        db.add(yc)
        db.flush()
        for l in c[6]:
            db.add(YogaLesson(
                course_id=yc.id, day_number=l[0], asana_name=l[1], sanskrit_name=l[2],
                difficulty=l[3], duration_minutes=l[4], instructions_json=l[5],
                safety_precautions=l[6], contraindications=l[7],
            ))


def _seed_questionnaires(db: Session) -> None:
    if db.query(Questionnaire).count() > 0:
        return

    # 1. Healthy Sleep Form (Upgraded from original Swastha Assist PDF!)
    sleep_q = Questionnaire(
        slug="healthy-sleep",
        title="Healthy Sleep Assessment",
        category="sleep",
        description="Explore your sleep timing, onset, continuity, daytime alertness, caffeine timing, and evening screen habits. Upgraded from the original Swastha Assist Healthy Sleep Form.",
        instrument_type="custom_wellness_worksheet",
        disclaimer="This is a custom non-clinical wellness questionnaire designed for self-reflection and habit guidance. It does not diagnose sleep disorders.",
    )
    db.add(sleep_q)
    db.flush()
    sleep_v = QuestionnaireVersion(questionnaire_id=sleep_q.id, version_number=1, is_current=True)
    db.add(sleep_v)
    db.flush()

    sleep_questions = [
        ("bedtime", "What time do you typically go to bed?", "time", [], None, 1),
        ("wake_time", "What time do you typically wake up?", "time", [], None, 2),
        ("sleep_hours", "On average, how many actual hours do you sleep per night?", "number", [{"min": 1, "max": 14, "step": 0.5, "unit": "hours"}], None, 3),
        ("fall_asleep_time", "How long does it usually take you to fall asleep?", "choice", [
            {"value": "under_15", "label": "Under 15 minutes"},
            {"value": "15_30", "label": "15 to 30 minutes"},
            {"value": "30_60", "label": "30 to 60 minutes"},
            {"value": "over_60", "label": "More than 60 minutes"},
        ], None, 4),
        ("night_awakenings", "How often do you wake up during the night and struggle to settle back?", "choice", [
            {"value": "rarely", "label": "Rarely (0–1 nights/week)"},
            {"value": "sometimes", "label": "Sometimes (2–3 nights/week)"},
            {"value": "frequently", "label": "Frequently (4+ nights/week)"},
        ], None, 5),
        ("restfulness_scale", "How rested do you generally feel on waking? (1 = exhausted, 5 = refreshed)", "scale", [{"min": 1, "max": 5}], None, 6),
        ("daytime_sleepiness", "How often do you feel sleepy during daytime work or study?", "choice", [
            {"value": "rarely", "label": "Rarely"},
            {"value": "sometimes", "label": "Sometimes"},
            {"value": "frequently", "label": "Frequently"},
        ], None, 7),
        ("shift_work", "Do you currently work rotating or night shifts?", "choice", [
            {"value": "no", "label": "No"},
            {"value": "yes", "label": "Yes"},
        ], None, 8),
        ("caffeine_timing", "When do you typically have your last tea, coffee, or caffeinated drink?", "choice", [
            {"value": "none", "label": "I avoid caffeine"},
            {"value": "morning_only", "label": "Morning only (before noon)"},
            {"value": "afternoon", "label": "Afternoon (12 PM – 5 PM)"},
            {"value": "evening", "label": "Evening (after 5 PM)"},
        ], None, 9),
        ("screens_before_bed", "How often do you use bright phone/laptop screens within 45 minutes of sleep?", "choice", [
            {"value": "rarely", "label": "Rarely"},
            {"value": "sometimes", "label": "Sometimes"},
            {"value": "almost_daily", "label": "Almost every night"},
        ], None, 10),
        ("breathing_concerns", "Has anyone noticed loud snoring, gasping, or breathing pauses while you sleep?", "choice", [
            {"value": "no", "label": "No / Not aware"},
            {"value": "yes", "label": "Yes"},
        ], None, 11),
    ]
    for q in sleep_questions:
        db.add(QuestionnaireQuestion(
            version_id=sleep_v.id, key=q[0], prompt=q[1], input_type=q[2],
            options_json=q[3], conditional_json=q[4], sort_order=q[5],
        ))

    # 2. Sanitation and Hygiene Form (Preserved from original Swastha Assist PDF!)
    hygiene_q = Questionnaire(
        slug="sanitation-hygiene",
        title="Sanitation & Hygiene Assessment",
        category="hygiene",
        description="Review everyday handwashing, oral care, drinking water safety, food handling, kitchen cleanliness, waste management, and home environment habits.",
        instrument_type="custom_wellness_worksheet",
        disclaimer="Custom educational self-assessment grounded in general WHO/MoHFW hygiene principles. Not a clinical inspection.",
    )
    db.add(hygiene_q)
    db.flush()
    hygiene_v = QuestionnaireVersion(questionnaire_id=hygiene_q.id, version_number=1, is_current=True)
    db.add(hygiene_v)
    db.flush()

    hygiene_questions = [
        ("handwash_meals", "Do you wash your hands with soap and clean water before meals and after using the washroom?", "choice", [
            {"value": "always", "label": "Always"},
            {"value": "often", "label": "Often"},
            {"value": "sometimes", "label": "Sometimes"},
            {"value": "rarely", "label": "Rarely"},
        ], None, 1),
        ("handwash_20s", "When washing hands, do you scrub thoroughly for at least 20 seconds?", "choice", [
            {"value": "always", "label": "Always"},
            {"value": "sometimes", "label": "Sometimes"},
            {"value": "rarely", "label": "Rarely"},
        ], None, 2),
        ("oral_hygiene", "How consistently do you brush your teeth and rinse?", "choice", [
            {"value": "daily_twice", "label": "Twice daily with gentle brushing"},
            {"value": "mostly", "label": "Once daily consistently"},
            {"value": "irregular", "label": "Irregularly"},
        ], None, 3),
        ("drinking_water_safety", "How is drinking water managed at home?", "choice", [
            {"value": "filtered_or_boiled", "label": "Filtered, RO, or boiled & stored covered"},
            {"value": "covered_only", "label": "Covered storage without filtration"},
            {"value": "uncertain", "label": "Uncertain / varies"},
        ], None, 4),
        ("food_hygiene", "Do you wash produce thoroughly and separate raw ingredients from cooked meals?", "choice", [
            {"value": "always", "label": "Always"},
            {"value": "often", "label": "Most of the time"},
            {"value": "sometimes", "label": "Occasionally"},
        ], None, 5),
        ("kitchen_cleanliness", "How regularly are kitchen counters wiped and cloths washed or replaced?", "choice", [
            {"value": "always", "label": "Daily"},
            {"value": "sometimes", "label": "A few times a week"},
            {"value": "rarely", "label": "Infrequently"},
        ], None, 6),
        ("waste_management", "How is household wet and dry waste handled?", "choice", [
            {"value": "covered_segregated", "label": "Covered bins & segregated wet/dry"},
            {"value": "covered_only", "label": "Covered bin, mixed waste"},
            {"value": "open_bin", "label": "Open bin"},
        ], None, 7),
        ("environment_cleanliness", "Are surrounding living areas ventilated and kept free of stagnant water?", "choice", [
            {"value": "always", "label": "Yes, checked regularly"},
            {"value": "sometimes", "label": "Sometimes"},
            {"value": "rarely", "label": "Needs attention"},
        ], None, 8),
    ]
    for q in hygiene_questions:
        db.add(QuestionnaireQuestion(
            version_id=hygiene_v.id, key=q[0], prompt=q[1], input_type=q[2],
            options_json=q[3], conditional_json=q[4], sort_order=q[5],
        ))


def _seed_articles_and_knowledge(db: Session) -> None:
    if db.query(Article).filter(Article.slug == "elements-of-healthy-kitchen").first() is None:
        _seed_core_articles_and_knowledge(db)
    _seed_charaka_articles_and_knowledge(db)


def _seed_charaka_articles_and_knowledge(db: Session) -> None:
    """Idempotently seed 8 paraphrased, safety-filtered Charaka Samhita (Volume I)
    reference articles into both the Health Library and Swastha AI RAG corpus.
    """
    charaka_articles = [
        ("charaka-three-doshas-gunas-rasas",
         "Charaka Samhita Foundations: Doshas, 20 Gunas & 6 Rasas",
         "traditional_wellness", "all",
         "Paraphrased overview of Vata, Pitta, Kapha, the properly aligned 10 opposite quality pairs, 6 tastes, and 4 types of Agni.",
         "Classical Charaka Samhita describes health as dynamic equilibrium across bodily qualities rather than rigid labels (Su1, Su26, Vi6, Vi8).\n\n"
         "**Three Doshas (Vata, Pitta, Kapha):** Vata (dry, light, mobile, cold) links to movement and rhythm; Pitta (hot, sharp, light) links to digestion and metabolism; Kapha (heavy, slow, smooth, stable) links to cohesion and endurance.\n\n"
         "**Ten Pairs of Qualities (20 Gunas, corrected alignment):** Heavy–Light (Guru–Laghu), Slow–Sharp (Manda–Tikshna), Cold–Hot (Shita–Ushna), Unctuous–Dry (Snigdha–Ruksha), Smooth–Coarse (Slakshna–Khara), Dense–Liquid (Sandra–Drava), Soft–Hard (Mridu–Kathina), Stable–Mobile (Sthira–Sara), Subtle–Gross (Sukshma–Sthula), and Clear–Cloudy (Vishada–Picchila).\n\n"
         "**Six Tastes (Rasas, Su1#66, Vi1#6):** Sweet (Earth + Water) calms Vata/Pitta; Sour (Earth + Fire) calms Vata; Salty (Water + Fire) calms Vata; Pungent (Fire + Air) calms Kapha; Bitter (Air + Space) calms Pitta/Kapha; Astringent (Air + Earth) calms Pitta/Kapha.\n\n"
         "**Four Types of Agni (Vi6#12):** Regular (balanced), Intense (Pitta-leaning), Mild (Kapha-leaning), and Irregular (Vata-leaning).\n\n"
         "*Historical cultural education only — not a diagnostic tool or medical prescription.*",
         6, "Charaka Samhita (Classical Reference)", "Volume I study citations: Su1, Su26, Vi1, Vi6, Vi8 (paraphrased)", None),
        ("charaka-ritucharya-six-seasons",
         "Ritucharya: Seasonal Living Across India's 6 Seasons",
         "traditional_wellness", "all",
         "How Charaka Samhita (Su6, Su17#114) adapts everyday warm meals, hydration, activity, and hygiene across Hemanta, Sisira, Vasanta, Grisma, Varsa, and Sarad.",
         "Charaka outlines six seasonal windows across the solar cycle — Adana (warming/drying: late winter, spring, summer) and Visarga (cooling/releasing: monsoon, autumn, early winter) (Su6#3-8).\n\n"
         "- **Early & Late Winter (Hemanta & Sisira, Nov–Mar):** Favor warm cooked meals, dals, sesame, gentle movement, morning sun, and warm water.\n"
         "- **Spring (Vasanta, Mar–May):** Accumulated Kapha rises; prefer lighter grains like barley and moong dal, leafy greens, and brisk morning activity.\n"
         "- **Summer (Grisma, May–Jul):** Emphasize hydration, cooling gourds/melons, diluted buttermilk, shade, and gentle evening walks.\n"
         "- **Monsoon (Varsa, Jul–Sep):** Digestion is gentler; prioritize filtered/boiled warm water, freshly cooked light soups, and thorough kitchen hygiene.\n"
         "- **Autumn (Sarad, Sep–Nov):** Accumulated Pitta peaks under clear sun; favor mild, cooling sweet/lightly bitter vegetables and calm pacing.\n\n"
         "*Modernized plant-forward summary — excludes historical wine/animal-meat prescriptions.*",
         5, "Charaka Samhita (Classical Reference)", "Sutrasthana Ch. 6 & Su17#114 (paraphrased)", None),
        ("charaka-dinacharya-natural-urges",
         "Dinacharya, Moderate Exercise & 13 Natural Urges",
         "traditional_wellness", "all",
         "Morning-to-evening hygiene habits, safe exercise pacing cues (Su7#31-35), and respectful awareness of natural bodily urges (Su7#5-24).",
         "Charaka's daily routine centers on gentle, repeatable habits: oral brushing and tongue cleaning, washing the face with clean water, optional warm oil self-massage (abhyanga) before bathing, and fresh clean clothing.\n\n"
         "**Moderate Exercise (Su7#31-35):** Stop while energized — with light sweat and deeper steady breathing — rather than pushing to dizziness or severe exhaustion. Take it easy during fever, acute illness, or unhealed injury.\n\n"
         "**Thirteen Natural Urges (Su7#5-24):** Habitually ignoring urges like urination, bowel movement, gas, sneezing, yawning, hunger, thirst, tears, sleep, or heavy breathing after exertion can add strain. Respond comfortably and safely — never force-induce vomiting or try DIY clinical cleansing at home.",
         5, "Charaka Samhita (Classical Reference)", "Sutrasthana Ch. 5 & Ch. 7 (paraphrased)", None),
        ("charaka-quarter-step-habit-change",
         "Quarter-Step Habit Change: Charaka's Sustainable Routine Method",
         "traditional_wellness", "all",
         "Why gradual 1/4-increment habit shifts every 2–3 days (Su7#36-37) stick far better than extreme overnight overhauls.",
         "In Sutrasthana 7#36-37, Charaka advises against abrupt all-or-nothing resets. Instead, taper an unhelpful habit in **one-quarter (25%) steps** while simultaneously introducing 25% of a healthier replacement, pausing 2–3 days between phases until the new habit settles naturally.\n\n"
         "Example: shifting late-night scrolling or evening tea/coffee earlier by small steps across two weeks, pairing each step with a calm wind-down routine in Swastha Assist's Routine Planner.",
         3, "Charaka Samhita (Classical Reference)", "Sutrasthana 7#36-37 (paraphrased)", None),
        ("charaka-nine-rules-eating-diet-variables",
         "Ahara Vidhi: 9 Rules of Eating, 8 Diet Variables & the 1/3 Rule",
         "food_habits", "all",
         "Mindful eating guidance from Vimanasthana (Vi1#21-24, Vi2#3) on warmth, portion awareness, pacing, and screen-free meals.",
         "Charaka outlines nine practical eating guidelines (Vi1#24): eat warm freshly prepared food, include modest healthy fat, eat appropriate quantity, wait until the previous meal has digested, choose harmonious pairings, eat in calm clean surroundings, avoid eating too fast, avoid eating too slowly, and eat without distraction (no screens or hurried multitasking).\n\n"
         "**The 1/3 Stomach Rule (Vi2#3):** Imagine leaving roughly one-third for solid food, one-third for fluids/soups, and one-third breathing room.\n\n"
         "**Eight Variables of Dieting (Vi1#21-22):** Inherent food nature (Prakriti), cooking/processing (Karana), combinations (Samyoga), quantity (Rashi), region (Desha), timing/season (Kala), eating habits (Upayogasamstha), and individual familiarity (Upayokta / Oka-Satmya).",
         5, "Charaka Samhita (Classical Reference)", "Vimanasthana Ch. 1–2 (paraphrased)", None),
        ("charaka-viruddha-ahara-food-pairings",
         "Viruddha Ahara: Understanding Traditional Incompatible Food Pairings",
         "healthy_kitchen", "all",
         "A balanced cultural guide to commonly cited Charaka food pairings (milk + fish, milk + sour fruits, heated honey, curd at night) beside honest modern nutrition context.",
         "Charaka uses *Viruddha Ahara* (Su26) to describe foods, proportions, temperatures, or seasons thought to clash in digestion — across 18 broader categories including place, time, dose, and preparation.\n\n"
         "Common household examples cited traditionally:\n"
         "- **Milk + fish** (Su26#82): Cooling vs warming potency lore; modern science finds no acute toxicity without allergies, though heavy combos may bother sensitive stomachs.\n"
         "- **Milk + sour fruits/citrus** (Su26#84): Acid curdles milk proteins (harmless nutritionally, occasionally uncomfortable if eaten rapidly).\n"
         "- **Honey + high heat** (Su26#84): Stir honey only into lukewarm drinks; avoid heating strongly, and never give honey to infants under 12 months (botulism risk).\n"
         "- **Honey + ghee in equal weight** (Su26#84): Traditional proportion caution (energy-dense sugar+fat blend).\n"
         "- **Plain curd heavily at night** (Su7#61-62): Prefer light daytime diluted buttermilk (takra) if late curd triggers reflux or heaviness.\n\n"
         "Use Swastha Assist's interactive pairing checker inside the Charaka Samhita hub to explore both classical and modern perspectives.",
         5, "Charaka Samhita (Classical Reference)", "Sutrasthana Ch. 7 & Ch. 26 (paraphrased + modern note)", None),
        ("charaka-achara-medhya-rasayana",
         "Achara Rasayana & Medhya Herbs: Behavioral Renewal & Safety",
         "traditional_wellness", "all",
         "Timeless ethical and lifestyle habits for mental clarity (Ci1.4#30-35) plus an evidence-aware safety primer on 4 classical Medhya herbs.",
         "While *Rasayana* is often mistaken only for tonics, Charaka concludes the chapter with **Achara (Behavioral) Rasayana** (Ci1.4#30-35): truthfulness, calm speech, freedom from chronic anger, steady sleep and activity, cleanliness, compassion toward elders and community, moderation, and alcohol-free living — attainable every day without buying supplements.\n\n"
         "**Four Classical Medhya Herbs (Ci1.3#30-31):** Mandukaparni (gotu kola), Yashtimadhu (licorice), Guduchi (giloy), and Shankhapushpi are noted historically for calm focus. **Critical safety note:** Concentrated licorice can elevate blood pressure, and unsupervised giloy supplements have been linked in case reports to liver injury. Always consult a qualified doctor before taking herbal extracts alongside medications.",
         4, "Charaka Samhita (Classical Reference)", "Cikitsisthana 1.3 & 1.4 (paraphrased + safety note)", None),
        ("charaka-mahakashayas-yavagu-panchakarma",
         "Mahakashayas, Kitchen Gruels (Yavagu) & Supervised Panchakarma Overview",
         "medicinal_plants", "all",
         "High-level educational guide to Charaka's 50 botanical categories (Su4), culinary-inspired gruels (Su2), and why Panchakarma belongs strictly under clinical supervision.",
         "**50 Mahakashaya Categories (Su4):** Charaka organizes 500 classical herbs into 10 groups of 5 (50 functional themes such as vitalizers, appetizers, skin-supporting, cooling, warming, and age-sustaining). Note on source fidelity: Group VIII's detailed listing in the study handbook omits anti-tussive (#36).\n\n"
         "**Kitchen-Safe Gruel Inspirations (Yavagu, Su2#17-33):** Warm rice-moong broth with ginger and cumin, barley-amla porridge, thin cumin buttermilk (takra), and puffed-rice hydration water offer gentle, nourishing meal ideas.\n\n"
         "**6 Actions (Shad Upakrama, Su22) & Panchakarma (Su7#46-50):** Reducing/nourishing concepts and the 5 classical cleansing procedures (Vamana, Virechana, Basti, Nasya, Raktamokshana) are **strictly supervised clinical procedures** — never DIY home cleanses. Mineral/metal recipes and Kalpasthana evacuatives are intentionally excluded for safety.",
         5, "Charaka Samhita (Classical Reference)", "Sutrasthana Ch. 2, Ch. 4, Ch. 7 & Ch. 22 (paraphrased)", None),
    ]

    for a in charaka_articles:
        if db.query(Article).filter(Article.slug == a[0]).first() is None:
            art = Article(
                slug=a[0], title=a[1], category=a[2], audience=a[3],
                summary=a[4], body_markdown=a[5], reading_minutes=a[6],
                review_status="awaiting_clinical_review",
                safety_note="Classical cultural & educational reference only — paraphrased with sutra citations. Not medical advice or prescription.",
            )
            db.add(art)
            db.flush()
            db.add(ArticleSource(article_id=art.id, organization=a[7], title=a[8], url=a[9]))
        if db.query(KnowledgeDocument).filter(KnowledgeDocument.title == a[1]).first() is None:
            db.add(KnowledgeDocument(
                title=a[1],
                category=a[2],
                source_org=a[7],
                source_url=a[9],
                content=f"{a[4]}\n{a[5]}",
                review_status="awaiting_clinical_review",
            ))


def _seed_core_articles_and_knowledge(db: Session) -> None:
    if db.query(Article).filter(Article.slug == "elements-of-healthy-kitchen").first() is not None:
        return

    articles_data = [
        ("elements-of-healthy-kitchen", "Elements of a Healthy Indian Kitchen", "healthy_kitchen", "all",
         "Practical cooking methods, safe storage, seasonal produce, and reducing unnecessary food waste in everyday homes.",
         "A healthy kitchen starts with simple habits rather than expensive ingredients. Favor gentle steaming, pressure-cooking, light sautéing, and fermentation (such as idli, dosa, and fresh curd) over repeated deep frying.\n\n**Food safety & storage**\n- Keep raw produce separate from ready-to-eat meals.\n- Cool cooked dishes promptly before refrigerating in clean covered containers.\n- Rotate dry grains, pulses, and spices in airtight jars away from stove heat and dampness.\n\n**Seasonal & waste-conscious eating**\nBuying local seasonal vegetables preserves freshness and lowers household food costs. Vegetable peels like clean bottle gourd skins and coriander stems can enrich chutneys and soups instead of being discarded.",
         5, "ICMR-NIN", "Dietary Guidelines for Indians (2024)", "https://www.nin.res.in"),
        ("satvik-rajsik-tamsik-guide", "Understanding Satvik, Rajsik & Tamsik Food Traditions", "traditional_wellness", "all",
         "Cultural and philosophical background of India's three traditional food classifications — clearly distinguished from clinical nutrition science.",
         "In classical Indian philosophy and traditional Ayurvedic texts, foods are often discussed through three qualitative categories (*gunas*): **Satvik**, **Rajsik**, and **Tamsik**.\n\n- **Satvik** traditionally refers to fresh, lightly seasoned, whole foods such as seasonal fruits, cooked vegetables, moong dal, whole grains, milk, and mild herbs — associated culturally with calmness and ease of digestion.\n- **Rajsik** traditionally describes richer, pungently spiced, or stimulating foods such as strong tea/coffee, heavy masalas, and sharply salted dishes.\n- **Tamsik** traditionally refers to heavily processed, stale, excessively fried, or repeatedly reheated foods associated with sluggishness.\n\n**Important distinction:** These are historical cultural and philosophical descriptions — **not** scientifically validated nutrition categories, and no food choice makes a person morally superior or inferior. Modern nutrition evaluates macro/micronutrients, food safety, balance, and individual medical needs.",
         5, "Swastha Assist Cultural Reference", "Classical Ayurvedic lifestyle overview (non-clinical)", None),
        ("dinacharya-ritucharya-basics", "Dinacharya & Ritucharya: Seasonal Daily Rhythm", "traditional_wellness", "all",
         "How traditional Indian morning-to-evening rhythms and seasonal awareness complement modern circadian health habits.",
         "*Dinacharya* describes structuring the day around predictable waking, hydration, gentle movement, unhurried meals, and calm rest — closely echoing modern sleep-hygiene and circadian-rhythm guidance.\n\n*Ritucharya* encourages noticing weather shifts (summer heat, monsoon humidity, winter dryness) when choosing clothing, hydration, and freshly prepared seasonal meals.\n\nUse these traditions as supportive lifestyle inspiration alongside evidence-based medical advice.",
         4, "Ministry of AYUSH (Public Overview)", "Traditional lifestyle concepts for general well-being", "https://ayush.gov.in"),
        ("kitchen-spices-herbs-safety", "Everyday Indian Herbs & Spices: Evidence & Safety", "medicinal_plants", "all",
         "Culinary appreciation of turmeric, ginger, tulsi, fenugreek, and cumin — with honest contraindications and interaction guidance.",
         "Indian kitchens naturally incorporate flavorful herbs and spices such as **turmeric (haldi)**, **ginger (adrak)**, **tulsi**, **cumin (jeera)**, and **fenugreek (methi)**.\n\nIn normal culinary amounts, these ingredients add aroma, variety, and cultural comfort to home-cooked meals. However:\n- **No herb or spice cures chronic disease.** Do not replace prescribed medicines with home remedies.\n- **Concentrated supplements can interact with medications.** For example, high-dose turmeric/ginger supplements may interact with blood-thinning medications, and concentrated fenugreek may affect blood glucose levels.\n- Always inform your doctor or pharmacist before taking herbal extracts alongside prescription medicines.",
         5, "WHO", "WHO Traditional Medicine Strategy (Reference context)", "https://www.who.int"),
        ("preventive-hand-food-hygiene", "Handwashing, Safe Water & Everyday Sanitation", "hygiene", "all",
         "Core household hygiene steps that reduce avoidable infections and protect family health.",
         "Regular handwashing with soap and clean running water for at least 20 seconds — especially before eating, before cooking, and after using the washroom — remains one of the most effective preventive public health habits.\n\nKeep drinking water in clean covered vessels, wash fruits and leafy greens thoroughly, segregate wet and dry household waste daily, and eliminate stagnant water containers around balconies or courtyards.",
         4, "WHO", "Water, Sanitation and Hygiene (WASH) Guidelines", "https://www.who.int"),
        ("home-kitchen-gardening", "Starting a Small Home Herb & Kitchen Garden", "gardening", "all",
         "Growing tulsi, coriander, mint, and curry leaves on sunlit balconies or windowsills for fresh everyday meals.",
         "Even a modest sunny balcony can sustain culinary herbs like **mint (pudina)**, **coriander (dhania)**, **tulsi**, and **curry leaves (kadi patta)**.\n\nUse well-draining pots, avoid standing water in saucers to prevent mosquito breeding, and water gently in the morning. Tending plants also offers a calm, screen-free daily habit.",
         3, "Swastha Assist Editorial Team", "Home wellness gardening primer (awaiting formal review)", None),
        ("basic-home-first-aid", "Everyday Home First Aid Preparedness", "first_aid", "all",
         "Essential items to keep in a household kit and knowing when to seek urgent emergency care.",
         "Keep a clearly labeled, dry, child-safe home kit containing sterile gauze, adhesive bandages, antiseptic solution, clean tweezers, a working digital thermometer, ORS (oral rehydration salts) packets, and emergency phone numbers (**112** in India).\n\nFor severe bleeding, chest pain, difficulty breathing, loss of consciousness, burns over large areas, or suspected poisoning, **call 112 immediately** or visit the nearest emergency department.",
         4, "MoHFW India", "Emergency helpline & public preparedness overview", "https://www.mohfw.gov.in"),
        ("preventing-lifestyle-diseases", "Understanding Lifestyle-Related Health Risks", "lifestyle_diseases", "adult",
         "How balanced meals, regular movement, adequate sleep, and routine check-ups support long-term preventive health.",
         "Rising rates of hypertension, type 2 diabetes, and sedentary fatigue in India highlight the value of preventive everyday habits: brisk walking or resistance movement, moderating excess added sugar and ultra-processed snacks, consistent sleep, stress management, and **routine check-ups with a qualified physician**.\n\nTracking measurements in your Digital Health Card can help you bring organized history to medical visits.",
         5, "ICMR", "Preventive NCD lifestyle awareness summary", "https://www.icmr.gov.in"),
        ("adolescent-growth-menstrual-wellbeing", "Adolescent Health, Puberty & Menstrual Well-Being", "advice_adolescent", "adolescent",
         "Supportive, stigma-free guidance for teenagers on growing bodies, menstrual hygiene, academic stress, sleep, and digital balance.",
         "Adolescence brings rapid physical, hormonal, and emotional change.\n\n**Menstrual & reproductive well-being:** Periods are a normal biological process. Track cycle dates privately if helpful, change sanitary products cleanly every 4–6 hours, stay hydrated, and consult a qualified doctor for severe pain, unusually heavy bleeding, or persistent irregularity.\n\n**Sleep, food & study stress:** Most teens need 8–10 hours of sleep and regular balanced meals — avoid crash diets or skipping breakfast. Short study breaks, outdoor play, and keeping phones out of reach before bedtime help mood and memory.",
         5, "MoHFW India", "Rashtriya Kishor Swasthya Karyakram (RKSK) educational reference", "https://www.mohfw.gov.in"),
        ("adult-work-life-shift-health", "Work-Life Balance, Desk Health & Shift-Work Routines", "advice_adult", "adult",
         "Practical strategies for working adults and homemakers navigating sedentary schedules, irregular shifts, and stress.",
         "Long desk hours increase neck, shoulder, and lower-back stiffness. Standing to stretch for 2–3 minutes every 45–60 minutes, walking briefly after lunch, and protecting one unhurried evening meal can improve day-to-day energy.\n\nFor shift workers, treat daytime sleep like night sleep: use blackout curtains, limit late-shift caffeine, and keep light, easily digestible meals during night hours.",
         4, "WHO", "Physical activity & sedentary behaviour recommendations", "https://www.who.int"),
        ("senior-healthy-ageing-guide", "Healthy Ageing, Gentle Movement & Fall Prevention", "advice_senior", "senior",
         "Practical, dignified support for older adults covering balance, safe home spaces, medication organization, and social connection.",
         "Healthy ageing centers on independence, comfort, and connection.\n\n- **Gentle movement:** Daily walks, chair yoga, and ankle/hip mobility help preserve confidence and balance.\n- **Home safety & fall prevention:** Ensure good hallway lighting, keep walkways free of loose rugs, install bathroom grab bars where needed, and keep frequently used items at waist height.\n- **Medication organization:** Maintain an updated list of medicines, doses, and prescribing doctors in your Digital Health Card and review them periodically with your physician.\n- **Social well-being:** Regular calls, neighborhood walks, or community gatherings support mood and memory.",
         5, "WHO", "Ageing and Health guidance summary", "https://www.who.int"),
        ("sanitation-waste-segregation", "Household Sanitation & Wet/Dry Waste Guide", "sanitation", "all",
         "Simple steps for segregating kitchen waste, managing odors, and maintaining clean neighborhood environments.",
         "Separating biodegradable kitchen waste (vegetable scraps, tea leaves, fruit peels) from dry recyclables (paper, clean plastic, glass) reduces landfill strain and keeps kitchens cleaner. Use covered bins emptied regularly and rinse recyclables before storage.",
         3, "Swastha Assist Editorial Team", "Community sanitation awareness reference", None),
        ("nutrition-protein-vegetarian-india", "Everyday Vegetarian Protein Sources in India", "nutrition", "all",
         "Affordable plant and dairy protein combinations using dals, chana, curd, paneer, soy, peanuts, and millets.",
         "Indian home cooking offers versatile protein options across budgets: combining cereals (roti/rice/millets) with pulses (moong, masoor, toor, chana, rajma) delivers complementary amino acids. Adding roasted chana, curd, buttermilk, paneer, sprouts, or peanuts lifts daily protein intake without costly supplements.",
         4, "ICMR-NIN", "Dietary Guidelines for Indians (reference context)", "https://www.nin.res.in"),
        ("food-habits-mindful-eating", "Mindful Eating & Regular Meal Timing", "food_habits", "all",
         "How slowing down, chewing thoroughly, and eating away from screens supports comfort and digestion.",
         "Eating slowly without phone or television distractions makes it easier to notice natural hunger and fullness cues. Keeping broadly predictable meal windows helps stabilize energy across work or study schedules.",
         3, "Swastha Assist Editorial Team", "Behavioral nutrition education (awaiting formal review)", None),
        ("sleep-foundations-guide", "Building Consistent, Restorative Sleep Habits", "sleep", "all",
         "Evidence-based steps to improve bedtime regularity, sleep environment, and daytime alertness.",
         "Key habits include waking at roughly the same time daily, getting morning daylight exposure, avoiding caffeine within 6 hours of bedtime, keeping the bedroom dark and cool, and giving yourself a 30–45 minute screen-free buffer before sleep.",
         4, "WHO / General Sleep Hygiene", "Evidence-based sleep hygiene principles", None),
    ]

    for a in articles_data:
        art = Article(
            slug=a[0], title=a[1], category=a[2], audience=a[3],
            summary=a[4], body_markdown=a[5], reading_minutes=a[6],
            review_status="awaiting_clinical_review",
            safety_note="Educational wellness information only — awaiting formal review by qualified healthcare professionals. Consult a licensed clinician for personal medical advice.",
        )
        db.add(art)
        db.flush()
        db.add(ArticleSource(article_id=art.id, organization=a[7], title=a[8], url=a[9]))

        # Mirror into RAG knowledge_documents for Swastha AI grounding
        db.add(KnowledgeDocument(
            title=a[1],
            category=a[2],
            source_org=a[7],
            source_url=a[9],
            content=f"{a[4]}\n{a[5]}",
            review_status="awaiting_clinical_review",
        ))


def _seed_demo_users(db: Session) -> None:
    # Admin user (least-privilege platform admin)
    if not db.query(User).filter(User.email == "admin@swastha-assist.local").first():
        admin = User(
            email="admin@swastha-assist.local",
            password_hash=hash_password("SwasthaAdmin!2026"),
            full_name="Platform Administrator (Demo)",
            role="admin",
            is_verified=True,
            is_demo=True,
            onboarding_completed=True,
        )
        db.add(admin)
        db.flush()
        db.add(UserProfile(user_id=admin.id, age_years=32, profession="Platform Admin", dietary_preference="vegetarian"))
        db.add(UserPreference(user_id=admin.id, language="en", timezone="Asia/Kolkata"))
        db.add(ReminderPreference(user_id=admin.id))

    # Demo regular user with explicitly labeled synthetic history
    if db.query(User).filter(User.email == "demo@swastha-assist.local").first():
        return

    demo = User(
        email="demo@swastha-assist.local",
        password_hash=hash_password("SwasthaDemo!2026"),
        full_name="Aarav Mehta (Demo Profile)",
        role="user",
        is_verified=True,
        is_demo=True,
        onboarding_completed=True,
    )
    db.add(demo)
    db.flush()

    db.add(UserProfile(
        user_id=demo.id,
        date_of_birth=date(1996, 5, 14),
        age_years=30,
        gender="male",
        region="North India (Delhi NCR)",
        profession="Software Engineer",
        work_status="working",
        work_hours_per_day=8.5,
        shift_work=False,
        wake_time="06:30",
        bedtime="22:30",
        activity_level="moderate",
        fitness_experience="beginner",
        dietary_preference="vegetarian",
        regional_cuisine="North Indian",
        cooking_availability="30_45_min",
        food_budget="moderate",
        wellness_goals_json=["Improve daily routine", "Improve sleep", "Improve nutrition", "Manage stress"],
    ))
    db.add(UserPreference(user_id=demo.id, language="en", timezone="Asia/Kolkata", ai_context_consent=True))
    db.add(ReminderPreference(user_id=demo.id))
    db.add(ConsentRecord(user_id=demo.id, consent_type="wellness_data_processing", granted=True, notes="Synthetic demo consent."))

    # Routine from template
    tmpl = ROUTINE_TEMPLATES["office_professional"]
    routine = Routine(user_id=demo.id, name="Weekday Office Routine (Demo)", template_type="office_professional", is_active=True)
    db.add(routine)
    db.flush()
    today = date.today()
    for idx, (title, cat, start, end) in enumerate(tmpl["activities"]):
        act = RoutineActivity(
            routine_id=routine.id, user_id=demo.id, title=title, category=cat,
            start_time=start, end_time=end, duration_minutes=calculate_duration_minutes(start, end),
            sort_order=idx,
        )
        db.add(act)
        db.flush()
        if idx < 4:
            db.add(RoutineCompletionLog(activity_id=act.id, user_id=demo.id, log_date=today, completed=True))

    # Habits & goals
    h1 = Habit(user_id=demo.id, title="Morning glass of water before tea", category="hydration", reminder_time="06:40")
    h2 = Habit(user_id=demo.id, title="20-minute post-lunch or evening walk", category="fitness", reminder_time="17:45")
    h3 = Habit(user_id=demo.id, title="Screen-free 30 minutes before sleep", category="sleep", reminder_time="22:00")
    db.add_all([h1, h2, h3])
    db.flush()
    for d in range(5):
        ld = today - timedelta(days=d)
        db.add(HabitLog(habit_id=h1.id, user_id=demo.id, log_date=ld, completed=True))
        if d % 2 == 0:
            db.add(HabitLog(habit_id=h2.id, user_id=demo.id, log_date=ld, completed=True))
        if d < 3:
            db.add(HabitLog(habit_id=h3.id, user_id=demo.id, log_date=ld, completed=True))

    db.add(WellnessGoal(
        user_id=demo.id, title="Build consistent 7.5-hour sleep window", category="sleep",
        horizon="short_term", description="Keep bedtime around 10:30 PM on weeknights.",
        target_date=today + timedelta(days=30), progress_percent=45,
        milestones_json=[
            {"label": "Complete Healthy Sleep Assessment", "done": True},
            {"label": "Avoid caffeine after 5 PM for 7 days", "done": False},
            {"label": "Log 14 consecutive sleep entries", "done": False},
        ],
    ))

    # Sleep, Hydration & Mood logs over last 6 days (synthetic demo data)
    for d, hrs, qual, mood_l, mood_s, energy, stress, water in [
        (5, 6.5, 3, "Calm", 4, 3, 3, 1800),
        (4, 7.0, 4, "Steady", 4, 4, 2, 2100),
        (3, 6.2, 3, "Tired", 3, 2, 4, 1600),
        (2, 7.5, 4, "Refreshed", 5, 4, 2, 2400),
        (1, 7.2, 4, "Calm", 4, 4, 2, 2200),
        (0, 7.6, 4, "Focused", 4, 4, 2, 1250),
    ]:
        ld = today - timedelta(days=d)
        db.add(SleepLog(user_id=demo.id, log_date=ld, bedtime="22:45", wake_time="06:15", duration_hours=hrs, quality_rating=qual))
        db.add(HydrationLog(user_id=demo.id, log_date=ld, amount_ml=water))
        db.add(MoodLog(
            user_id=demo.id, mood_label=mood_l, mood_score=mood_s, energy_level=energy,
            stress_level=stress, sleep_quality=qual,
            logged_at=datetime.now(timezone.utc) - timedelta(days=d),
        ))

    # Demo active meal plan
    recipes = db.query(Recipe).filter(Recipe.dietary_type.in_(["vegetarian", "vegan"])).all()
    if recipes:
        mp = MealPlan(user_id=demo.id, title="Weekly Balanced Vegetarian Plan (Demo)", week_start_date=today - timedelta(days=today.weekday()), dietary_preference="vegetarian")
        db.add(mp)
        db.flush()
        by_type = {}
        for r in recipes:
            by_type.setdefault(r.meal_type, []).append(r)
        for day_i in range(7):
            for slot in ("breakfast", "mid_morning", "lunch", "evening_snack", "dinner"):
                opts = by_type.get(slot, recipes)
                chosen = opts[day_i % len(opts)]
                db.add(MealPlanItem(meal_plan_id=mp.id, day_index=day_i, meal_slot=slot, recipe_id=chosen.id))

    # Demo Health Card (explicitly synthetic)
    db.add(HealthProfile(
        user_id=demo.id, blood_group="B+", height_cm=174.0, weight_kg=71.0,
        emergency_contact_name="Priya Mehta (Demo Contact)",
        emergency_contact_relation="Sister",
        emergency_contact_phone="+91-00000-00000",
        relevant_history="Synthetic demo record — no real clinical history.",
    ))
    db.add(Allergy(user_id=demo.id, allergen="Dust mites", severity="mild", reaction_notes="Occasional sneezing (synthetic demo)"))
    db.add(MedicalCondition(user_id=demo.id, condition_name="Mild seasonal allergic rhinitis (demo)", status="managed"))
    db.add(Medication(user_id=demo.id, name="Vitamin D3 supplement (demo entry)", dosage_note="As advised by clinician", schedule_note="Weekly with lunch"))

    for d, mtype, v1, v2, unit in [
        (28, "blood_pressure", 118, 76, "mmHg"),
        (14, "blood_pressure", 120, 78, "mmHg"),
        (10, "blood_glucose", 94, None, "mg/dL"),
        (5, "heart_rate", 72, None, "bpm"),
        (2, "spo2", 98, None, "%"),
        (1, "weight", 71.0, None, "kg"),
    ]:
        db.add(HealthMeasurement(
            user_id=demo.id, measurement_type=mtype, value_primary=v1, value_secondary=v2,
            unit=unit, source="user_entered", verified_clinically=False,
            notes="Synthetic demo measurement",
            measured_at=datetime.now(timezone.utc) - timedelta(days=d),
        ))

    db.add(HealthJournalEntry(
        user_id=demo.id, entry_date=today - timedelta(days=1),
        title="Evening walk helped sleep quality",
        content="Felt noticeably lighter after a 25-minute walk without checking messages. Dinner at 8 PM kept morning energy steady.",
        mood_label="Calm", sleep_hours=7.2, energy_level=4,
        tags_json=["walk", "sleep", "evening"],
    ))
    db.add(ReflectionEntry(
        user_id=demo.id, category="personal_strengths", cadence="weekly",
        title="Staying consistent with morning water and stretching",
        content="Even on busy sprint days, taking 10 minutes before opening my laptop sets a calmer tone.",
        entry_date=today - timedelta(days=2),
    ))
    db.add(WorkoutLog(user_id=demo.id, session_title="Day 1 — Joint Warm-Up & Posture Walk", duration_minutes=20, perceived_effort=3))

    first_lesson = db.query(YogaLesson).first()
    if first_lesson:
        db.add(LessonProgress(user_id=demo.id, course_id=first_lesson.course_id, lesson_id=first_lesson.id, completed=True, saved=True))

    db.add(Notification(
        user_id=demo.id,
        title="Welcome to your Swastha Assist demo workspace",
        message="This account uses clearly labeled synthetic records so you can explore every pillar safely. Create a new account anytime for a blank workspace.",
        category="system",
    ))

    # One clearly labeled sample community discussion
    post = CommunityPost(
        user_id=demo.id,
        author_display_name="Aarav M. (Demo)",
        category="routine",
        title="Simple ways to protect a 30-minute wind-down after work?",
        body="I've started placing my phone to charge outside the bedroom around 10 PM and reading for 20 minutes. Curious what small evening habits others have kept up consistently.",
    )
    db.add(post)
    db.flush()
    db.add(CommunityComment(
        post_id=post.id,
        user_id=demo.id,
        author_display_name="Aarav M. (Demo)",
        body="Update: keeping a notebook nearby to jot down tomorrow's top 3 tasks also helped stop late-night thinking loops.",
    ))

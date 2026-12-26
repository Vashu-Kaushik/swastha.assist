'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { BookOpen, Clock, Heart, Leaf, Plus, RefreshCw, Search, ShoppingBasket, Trash2, X } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { MacroRing } from '@/components/MacroRing';
import { AIRecommendationCard } from '@/components/AIRecommendationCard';

interface NutritionMetrics {
  eligible_for_adult_bmi: boolean;
  bmi: number | null;
  category: string | null;
  estimated_daily_energy_kcal: number | null;
  formula_note: string;
  limitations: string[];
}

interface Recipe {
  id: string;
  title: string;
  meal_type: string;
  dietary_type: string;
  traditional_guna: string | null;
  region: string;
  prep_minutes: number;
  portion_description: string;
  approx_cost_inr: number | null;
  energy_kcal_per_serving: number | null;
  protein_g_per_serving: number | null;
  carbs_g_per_serving?: number | null;
  fat_g_per_serving?: number | null;
  instructions?: string[];
  cooking_notes?: string | null;
  ingredients?: { name: string; quantity: number; unit: string }[];
  allergens: string[];
  image_url?: string | null;
  is_custom?: boolean;
  bookmarked?: boolean;
}

const PRESET_RECIPE_PHOTOS = [
  { url: '/images/wellness-bowl.jpg', label: 'Wellness Bowl' },
  { url: '/images/healthy-kitchen-thali.jpg', label: 'Indian Thali' },
  { url: '/images/satvic-green-smoothie.jpg', label: 'Green Smoothie' },
  { url: '/images/satvic-cauliflower-soup.jpg', label: 'Warm Soup' },
  { url: '/images/satvic-sprouted-salad.jpg', label: 'Sprouted Salad' },
  { url: '/images/satvic-veg-momos.jpg', label: 'Steamed Momos' },
  { url: '/images/satvic-jowar-nachos.jpg', label: 'Jowar Nachos' },
  { url: '/images/satvic-coconut-kulfi.jpg', label: 'Coconut Kulfi' },
  { url: '/images/ayurvedic-spices.jpg', label: 'Spices & Herbs' },
  { url: '/images/morning-sunrise.jpg', label: 'Morning Plate' },
];

interface DiaryData {
  date: string;
  eligible_for_energy_target: boolean;
  reference_energy_kcal: number | null;
  reference_macros: {
    protein_g: number | null;
    carbs_g: number | null;
    fat_g: number | null;
    fiber_g: number | null;
  };
  totals: {
    energy_kcal: number;
    protein_g: number;
    carbs_g: number;
    fat_g: number;
    fiber_g: number;
  };
  entries: {
    id: string;
    meal_slot: string;
    item_name: string;
    serving_label: string;
    servings: number;
    energy_kcal: number;
    protein_g: number;
    carbs_g: number;
    fat_g: number;
    fiber_g: number;
  }[];
}

interface MealPlan {
  id: string;
  title: string;
  dietary_preference: string;
  is_active: boolean;
  items: {
    id: string;
    day_index: number;
    meal_slot: string;
    recipe: Recipe | null;
  }[];
}

interface FoodItem {
  id: string;
  name: string;
  hindi_name: string | null;
  category: string;
  serving_label: string;
  traditional_guna: string | null;
  approx_cost_inr: number | null;
  allergens: string[];
  source_reference: string;
  nutrients: { energy_kcal: number; protein_g: number; carbs_g: number; fat_g: number; fiber_g: number; calcium_mg: number } | null;
}

interface GroceryList {
  id: string;
  title: string;
  items: { id: string; item_name: string; quantity_label: string; category: string; checked: boolean }[];
}

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const MEAL_SLOTS = [
  { key: 'breakfast', label: 'Breakfast' },
  { key: 'mid_morning', label: 'Mid-Morning' },
  { key: 'lunch', label: 'Lunch' },
  { key: 'evening_snack', label: 'Evening Snack' },
  { key: 'dinner', label: 'Dinner' },
];

interface CuisineAdvisorData {
  suggested_focus: string;
  active_focus: string;
  focus_details: { label: string; guidance: string };
  all_focus_options: { key: string; label: string }[];
  cuisines: string[];
  influencing_factors: string[];
  is_minor_safe: boolean;
  disclaimer: string;
  recommended_recipes: Recipe[];
}

export default function NutritionPage() {
  const [tab, setTab] = useState<'diary' | 'satvic' | 'advisor' | 'planner' | 'foods' | 'grocery'>('diary');
  const [metrics, setMetrics] = useState<NutritionMetrics | null>(null);
  const [diary, setDiary] = useState<DiaryData | null>(null);
  const [advisor, setAdvisor] = useState<CuisineAdvisorData | null>(null);
  const [selectedCuisine, setSelectedCuisine] = useState('All');
  const [selectedFocus, setSelectedFocus] = useState('');
  const [plans, setPlans] = useState<MealPlan[]>([]);
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [foods, setFoods] = useState<FoodItem[]>([]);
  const [groceries, setGroceries] = useState<GroceryList[]>([]);
  const [selectedDay, setSelectedDay] = useState(0);
  const [dietPref, setDietPref] = useState('vegetarian');
  const [foodSearch, setFoodSearch] = useState('');
  const [swapItemId, setSwapItemId] = useState<string | null>(null);

  // Quick-add Diary Picker
  const [addSlot, setAddSlot] = useState<string | null>(null);
  const [pickerSearch, setPickerSearch] = useState('');
  const [servings, setServings] = useState('1');
  const [recipeModal, setRecipeModal] = useState<Recipe | null>(null);

  // Satvic & Custom Recipe Controls
  const [recipeSearch, setRecipeSearch] = useState('');
  const [savedOnly, setSavedOnly] = useState(false);
  const [showAddRecipe, setShowAddRecipe] = useState(false);
  const [recipeNotice, setRecipeNotice] = useState('');
  const [recipeError, setRecipeError] = useState('');
  const [newRecipe, setNewRecipe] = useState({
    title: '',
    meal_type: 'breakfast',
    dietary_type: 'vegan',
    traditional_guna: 'satvik',
    region: 'Satvic Kitchen',
    prep_minutes: '20',
    servings: '2',
    portion_description: '1 generous bowl',
    approx_cost_inr: '40',
    energy_kcal_per_serving: '220',
    protein_g_per_serving: '8',
    carbs_g_per_serving: '32',
    fat_g_per_serving: '6',
    image_url: '/images/wellness-bowl.jpg',
    cooking_notes: '',
    ingredientsText: 'Moong dal, 1, cup\nFresh spinach, 1, cup',
    stepsText: 'Wash and prep all fresh ingredients.\nCook gently with whole spices.\nServe warm with fresh lime.',
  });

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const param = new URLSearchParams(window.location.search).get('tab');
    if (param && ['diary', 'satvic', 'advisor', 'planner', 'foods', 'grocery'].includes(param)) {
      setTab(param as 'diary' | 'satvic' | 'advisor' | 'planner' | 'foods' | 'grocery');
    }
  }, []);

  const loadAll = useCallback(async () => {
    const advParams = new URLSearchParams();
    if (selectedCuisine && selectedCuisine !== 'All') advParams.set('cuisine', selectedCuisine);
    if (selectedFocus) advParams.set('focus_override', selectedFocus);
    const [m, d, adv, p, r, f, g] = await Promise.all([
      apiFetch<NutritionMetrics>('/nutrition/profile-metrics'),
      apiFetch<DiaryData>('/nutrition/diary'),
      apiFetch<CuisineAdvisorData>(`/nutrition/cuisine-advisor?${advParams.toString()}`),
      apiFetch<MealPlan[]>('/meal-plans'),
      apiFetch<Recipe[]>('/recipes'),
      apiFetch<FoodItem[]>(`/foods${foodSearch ? `?search=${encodeURIComponent(foodSearch)}` : ''}`),
      apiFetch<GroceryList[]>('/grocery-lists'),
    ]);
    setMetrics(m);
    setDiary(d);
    setAdvisor(adv);
    setPlans(p);
    setRecipes(r);
    setFoods(f);
    setGroceries(g);
  }, [foodSearch, selectedCuisine, selectedFocus]);

  useEffect(() => {
    loadAll().catch(() => {});
  }, [loadAll]);

  const activePlan = plans.find((p) => p.is_active) || plans[0] || null;
  const dayMeals = activePlan ? activePlan.items.filter((i) => i.day_index === selectedDay) : [];

  const logFoodToDiary = async (slot: string, opts: { food_id?: string; recipe_id?: string }) => {
    await apiFetch('/nutrition/diary', {
      method: 'POST',
      body: JSON.stringify({
        meal_slot: slot,
        servings: Math.max(0.25, Number(servings) || 1),
        ...opts,
      }),
    });
    setAddSlot(null);
    setPickerSearch('');
    setServings('1');
    loadAll();
  };

  const removeDiaryEntry = async (id: string) => {
    await apiFetch(`/nutrition/diary/${id}`, { method: 'DELETE' });
    loadAll();
  };

  const generatePlan = async () => {
    await apiFetch('/meal-plans/generate', {
      method: 'POST',
      body: JSON.stringify({ title: `Weekly ${dietPref} Indian Plan`, dietary_preference: dietPref }),
    });
    loadAll();
  };

  const swapMeal = async (itemId: string, recipeId: string) => {
    await apiFetch(`/meal-plans/items/${itemId}/swap`, {
      method: 'PATCH',
      body: JSON.stringify({ recipe_id: recipeId }),
    });
    setSwapItemId(null);
    loadAll();
  };

  const buildGroceries = async () => {
    await apiFetch('/grocery-lists/from-active-plan', { method: 'POST' });
    setTab('grocery');
    loadAll();
  };

  const toggleGrocery = async (itemId: string, current: boolean) => {
    await apiFetch(`/grocery-lists/items/${itemId}`, {
      method: 'PATCH',
      body: JSON.stringify({ checked: !current }),
    });
    loadAll();
  };

  const toggleRecipeBookmark = async (recipeId: string) => {
    const res = await apiFetch<{ bookmarked: boolean }>(`/recipes/${recipeId}/bookmark`, { method: 'POST' });
    setRecipes((prev) => prev.map((r) => (r.id === recipeId ? { ...r, bookmarked: res.bookmarked } : r)));
    setRecipeModal((prev) => (prev && prev.id === recipeId ? { ...prev, bookmarked: res.bookmarked } : prev));
  };

  const deleteCustomRecipe = async (recipeId: string) => {
    await apiFetch(`/recipes/${recipeId}`, { method: 'DELETE' });
    setRecipeModal(null);
    setRecipeNotice('Custom recipe removed.');
    loadAll();
  };

  const submitCustomRecipe = async (e: React.FormEvent) => {
    e.preventDefault();
    setRecipeError('');
    const ingredients = newRecipe.ingredientsText
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line) => {
        const [name, qty, unit] = line.split(',').map((p) => p.trim());
        return { name: name || line, quantity: Math.max(0.1, Number(qty) || 1), unit: unit || 'unit', category: 'produce' };
      });
    const instructions = newRecipe.stepsText
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean);
    if (!ingredients.length || !instructions.length) {
      setRecipeError('Please add at least one ingredient and one method step.');
      return;
    }
    try {
      await apiFetch('/recipes', {
        method: 'POST',
        body: JSON.stringify({
          title: newRecipe.title.trim(),
          meal_type: newRecipe.meal_type,
          dietary_type: newRecipe.dietary_type,
          traditional_guna: newRecipe.traditional_guna,
          region: newRecipe.region.trim() || 'Satvic Kitchen',
          prep_minutes: Math.max(1, Number(newRecipe.prep_minutes) || 20),
          servings: Math.max(1, Number(newRecipe.servings) || 2),
          portion_description: newRecipe.portion_description.trim() || '1 bowl',
          approx_cost_inr: Number(newRecipe.approx_cost_inr) || null,
          energy_kcal_per_serving: Number(newRecipe.energy_kcal_per_serving) || null,
          protein_g_per_serving: Number(newRecipe.protein_g_per_serving) || null,
          carbs_g_per_serving: Number(newRecipe.carbs_g_per_serving) || null,
          fat_g_per_serving: Number(newRecipe.fat_g_per_serving) || null,
          image_url: newRecipe.image_url,
          cooking_notes: newRecipe.cooking_notes.trim() || null,
          ingredients,
          instructions,
        }),
      });
      setShowAddRecipe(false);
      setRecipeNotice(`Added "${newRecipe.title.trim()}" to your recipe gallery!`);
      setTab('satvic');
      setNewRecipe({ ...newRecipe, title: '', cooking_notes: '' });
      loadAll();
    } catch (err) {
      setRecipeError(err instanceof Error ? err.message : 'Could not save recipe.');
    }
  };

  const filteredPickerRecipes = recipes.filter((r) =>
    r.title.toLowerCase().includes(pickerSearch.toLowerCase())
  );
  const filteredPickerFoods = foods.filter(
    (f) =>
      f.name.toLowerCase().includes(pickerSearch.toLowerCase()) ||
      (f.hindi_name || '').toLowerCase().includes(pickerSearch.toLowerCase())
  );

  return (
    <div className="space-y-7">
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-forest">Module 02 · Balanced Indian Food</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Nutrition &amp; Food Diary</h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Track daily meals, protein, carbs, fats &amp; fiber — plus explore{' '}
            <Link href="/dashboard/healthy-kitchen" className="font-semibold text-forest underline">Healthy Kitchen &amp; Challenges</Link>{' '}
            and{' '}
            <Link href="/dashboard/charaka?tab=food" className="font-semibold text-terracotta underline">Charaka 9 Rules &amp; Pairing Checker</Link>.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => {
              setRecipeError('');
              setShowAddRecipe(true);
            }}
            className="btn-primary shrink-0 whitespace-nowrap py-2 px-3.5 text-xs"
          >
            <Plus className="h-3.5 w-3.5" /> Add Recipe
          </button>
          <button type="button" onClick={buildGroceries} disabled={!activePlan} className="btn-secondary shrink-0 whitespace-nowrap py-2 px-3.5 text-xs">
            <ShoppingBasket className="h-3.5 w-3.5" /> Generate Grocery List
          </button>
        </div>
      </div>

      {recipeNotice && (
        <div className="flex items-center justify-between rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs font-medium text-forest">
          <span>{recipeNotice}</span>
          <button type="button" onClick={() => setRecipeNotice('')} aria-label="Dismiss notice">
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* AI Regional Diet, Budget & 4-Cuisine Recommendations */}
      <AIRecommendationCard domain="nutrition" heading="Swastha AI · Diet, State Cuisine & Budget Guide" />

      {/* MyFitnessPal / HealthifyMe inspired Circular Macro Ring */}
      {diary && (
        <MacroRing
          loggedKcal={diary.totals.energy_kcal}
          targetKcal={diary.reference_energy_kcal}
          proteinG={diary.totals.protein_g}
          targetProteinG={diary.reference_macros.protein_g}
          carbsG={diary.totals.carbs_g}
          targetCarbsG={diary.reference_macros.carbs_g}
          fatG={diary.totals.fat_g}
          targetFatG={diary.reference_macros.fat_g}
          fiberG={diary.totals.fiber_g}
          targetFiberG={diary.reference_macros.fiber_g}
          eligibleForTarget={diary.eligible_for_energy_target}
        />
      )}

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-line pb-3">
        {[
          { key: 'diary', label: 'Daily Food Diary' },
          { key: 'satvic', label: `Satvic Gallery (${recipes.filter((r) => r.region === 'Satvic Kitchen' || r.is_custom).length})` },
          { key: 'advisor', label: 'Cuisine & Diet Focus' },
          { key: 'planner', label: 'Weekly Meal Planner' },
          { key: 'foods', label: 'Indian Food Database' },
          { key: 'grocery', label: `Grocery Lists (${groceries.length})` },
        ].map((t) => (
          <button
            key={t.key}
            type="button"
            onClick={() => setTab(t.key as 'diary' | 'satvic' | 'advisor' | 'planner' | 'foods' | 'grocery')}
            className={`rounded-md px-4 py-2 text-sm font-semibold transition-colors ${
              tab === t.key ? 'bg-forest text-white' : 'text-ink-secondary hover:bg-white hover:text-ink'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Satvic-Inspired Whole-Food Recipe Gallery */}
      {tab === 'satvic' && (() => {
        const q = recipeSearch.trim().toLowerCase();
        const satvicRecipes = recipes.filter((r) => {
          const inGallery = r.region === 'Satvic Kitchen' || r.is_custom || savedOnly;
          if (!inGallery) return false;
          if (savedOnly && !r.bookmarked) return false;
          if (q && !r.title.toLowerCase().includes(q) && !(r.cooking_notes || '').toLowerCase().includes(q)) return false;
          return true;
        });
        const savedCount = recipes.filter((r) => r.bookmarked).length;
        return (
          <div className="space-y-6">
            <section className="surface-card flex flex-col justify-between gap-4 border-l-4 border-l-forest p-6 lg:flex-row lg:items-center">
              <div className="space-y-1.5">
                <p className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-forest">
                  <Leaf className="h-3.5 w-3.5" /> Whole-Food Plant Kitchen · Oil-Free · Dairy-Free · Unrefined
                </p>
                <h2 className="font-serif text-2xl font-semibold text-ink">Satvic &amp; Custom Recipe Gallery</h2>
                <p className="max-w-2xl text-sm leading-relaxed text-ink-secondary">
                  Ten original Swastha Assist Satvic-inspired recipes — smoothies, soups, sprouted salads,
                  breakfast chillas, pancakes, reinvented snacks, and natural desserts — plus your own added family recipes.
                </p>
              </div>
              <div className="flex flex-wrap gap-2 shrink-0">
                <button type="button" onClick={() => setShowAddRecipe(true)} className="btn-primary whitespace-nowrap px-4 py-2 text-xs">
                  <Plus className="h-3.5 w-3.5" /> Add Your Recipe
                </button>
                <Link href="/dashboard/healthy-kitchen" className="btn-secondary whitespace-nowrap px-4 py-2 text-xs">
                  7 Natural Living Practices
                </Link>
              </div>
            </section>

            {/* Interactive Search & Saved Filter Bar */}
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="relative flex-1 max-w-md">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-ink-secondary" />
                <input
                  value={recipeSearch}
                  onChange={(e) => setRecipeSearch(e.target.value)}
                  placeholder="Search recipes (e.g. momos, chilla, ragi, smoothie)..."
                  className="input-field !pl-10 py-2 text-xs"
                />
              </div>
              <button
                type="button"
                onClick={() => setSavedOnly((v) => !v)}
                className={`inline-flex items-center gap-1.5 rounded-md border px-3.5 py-2 text-xs font-semibold transition-colors ${
                  savedOnly ? 'border-terracotta bg-terracotta-light text-terracotta' : 'border-line bg-white text-ink-secondary hover:text-ink'
                }`}
              >
                <Heart className={`h-3.5 w-3.5 ${savedOnly ? 'fill-terracotta' : ''}`} />
                Saved Favorites ({savedCount})
              </button>
            </div>

            {satvicRecipes.length === 0 ? (
              <div className="surface-card p-10 text-center text-sm text-ink-secondary">
                {savedOnly
                  ? 'No saved recipes yet — tap the heart icon on any recipe card to save favorites here.'
                  : 'No recipes matched your search.'}
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
                {satvicRecipes.map((r) => (
                  <article
                    key={r.id}
                    className="surface-card group flex flex-col overflow-hidden transition-shadow hover:shadow-md"
                  >
                    <div className="relative aspect-[16/10] w-full overflow-hidden bg-ivory">
                      <button
                        type="button"
                        onClick={() => setRecipeModal(r)}
                        className="block h-full w-full text-left"
                        aria-label={`View recipe for ${r.title}`}
                      >
                        <img
                          src={r.image_url || '/images/wellness-bowl.jpg'}
                          alt={r.title}
                          className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-[1.03]"
                        />
                      </button>
                      <span className="absolute left-3 top-3 rounded bg-forest/90 px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-white">
                        {r.is_custom ? 'Custom · ' : ''}{r.meal_type.replace(/_/g, ' ')}
                      </span>
                      <button
                        type="button"
                        onClick={() => toggleRecipeBookmark(r.id)}
                        aria-label={r.bookmarked ? 'Remove from favorites' : 'Save to favorites'}
                        className="absolute right-3 top-3 rounded-full bg-white/95 p-1.5 text-ink shadow hover:bg-white"
                      >
                        <Heart className={`h-3.5 w-3.5 ${r.bookmarked ? 'fill-terracotta text-terracotta' : 'text-ink-secondary'}`} />
                      </button>
                      <span className="absolute bottom-3 right-3 inline-flex items-center gap-1 rounded bg-white/95 px-2 py-0.5 text-[11px] font-semibold text-ink">
                        <Clock className="h-3 w-3 text-forest" /> {r.prep_minutes}m
                      </span>
                    </div>

                    <div className="flex flex-1 flex-col p-5">
                      <p className="text-[11px] font-bold uppercase tracking-wider text-terracotta">
                        {r.is_custom ? r.region : 'Oil-Free · Dairy-Free · Unrefined'}
                      </p>
                      <h3 className="mt-1.5 font-serif text-xl font-semibold leading-snug text-ink">
                        {r.title}
                      </h3>
                      <p className="mt-1.5 flex-1 text-xs leading-relaxed text-ink-secondary">
                        {r.cooking_notes || r.portion_description}
                      </p>

                      <div className="mt-4 flex flex-wrap gap-1.5 text-[11px] font-semibold text-ink-secondary">
                        <span className="rounded bg-ivory px-2 py-0.5">{r.energy_kcal_per_serving ?? '—'} kcal</span>
                        <span className="rounded bg-sage-light px-2 py-0.5 text-forest">{r.protein_g_per_serving ?? '—'}g P</span>
                        <span className="rounded bg-ivory px-2 py-0.5">{r.carbs_g_per_serving ?? '—'}g C</span>
                        <span className="rounded bg-ivory px-2 py-0.5">{r.fat_g_per_serving ?? '—'}g F</span>
                        {r.approx_cost_inr ? (
                          <span className="rounded bg-ivory px-2 py-0.5">~₹{r.approx_cost_inr}</span>
                        ) : null}
                      </div>

                      <div className="mt-4 flex items-center justify-between border-t border-line pt-3.5">
                        <button
                          type="button"
                          onClick={() => setRecipeModal(r)}
                          className="inline-flex items-center gap-1.5 text-xs font-semibold text-ink hover:text-forest"
                        >
                          <BookOpen className="h-3.5 w-3.5" /> Recipe
                        </button>
                        <div className="flex items-center gap-2">
                          {r.is_custom && (
                            <button
                              type="button"
                              onClick={() => deleteCustomRecipe(r.id)}
                              className="rounded p-1.5 text-ink-secondary hover:text-status-error"
                              aria-label="Delete custom recipe"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          )}
                          <button
                            type="button"
                            onClick={() => {
                              logFoodToDiary(
                                r.meal_type === 'mid_morning' || r.meal_type === 'evening_snack'
                                  ? r.meal_type
                                  : r.meal_type === 'breakfast'
                                  ? 'breakfast'
                                  : r.meal_type === 'dinner'
                                  ? 'dinner'
                                  : 'lunch',
                                { recipe_id: r.id }
                              );
                              setTab('diary');
                            }}
                            className="btn-primary px-3 py-1.5 text-xs"
                          >
                            + Log
                          </button>
                        </div>
                      </div>
                    </div>
                  </article>
                ))}
              </div>
            )}

            <p className="rounded-md border border-line bg-white px-4 py-3 text-[11px] leading-relaxed text-ink-secondary">
              <strong className="text-ink">Source &amp; Transparency Note:</strong> Your uploaded Satvic Food Book 2 PDF
              is 396.7 MB (above the 100 MB file-read limit), so these are original Swastha Assist household recipes
              authored around the book&apos;s broad category structure without copying copyrighted text verbatim. Nutrient
              values are approximate household estimates for educational guidance, not clinical prescriptions.
            </p>
          </div>
        );
      })()}

      {/* Cuisine & Diet Focus Advisor (inspired by uploaded dataset taxonomy) */}
      {tab === 'advisor' && advisor && (
        <div className="space-y-6">
          <section className="surface-card space-y-5 p-6">
            <div className="flex flex-col justify-between gap-4 border-b border-line pb-4 lg:flex-row lg:items-start">
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-terracotta">
                  4-Cuisine Personalized Explorer
                </p>
                <h2 className="mt-1 font-serif text-2xl font-semibold text-ink">
                  {advisor.focus_details.label}
                </h2>
                <p className="mt-1.5 max-w-2xl text-sm leading-relaxed text-ink-secondary">
                  {advisor.focus_details.guidance}
                </p>
              </div>
              <div className="rounded-md border border-line bg-ivory p-3.5 text-xs lg:max-w-xs">
                <p className="font-bold text-ink">What shaped this suggestion:</p>
                <ul className="mt-1.5 space-y-1 text-ink-secondary">
                  {advisor.influencing_factors.map((f, i) => <li key={i}>• {f}</li>)}
                </ul>
              </div>
            </div>

            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-ink-secondary mr-1">Cuisine:</span>
                {advisor.cuisines.map((c) => (
                  <button
                    key={c}
                    type="button"
                    onClick={() => setSelectedCuisine(c)}
                    className={`rounded-md border px-3 py-1.5 text-xs font-semibold transition-colors ${
                      selectedCuisine === c
                        ? 'border-forest bg-forest text-white'
                        : 'border-line bg-white text-ink-secondary hover:text-ink'
                    }`}
                  >
                    {c}
                  </button>
                ))}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-ink-secondary mr-1">Focus:</span>
                {advisor.all_focus_options.map((opt) => (
                  <button
                    key={opt.key}
                    type="button"
                    disabled={advisor.is_minor_safe && opt.key !== 'balanced'}
                    onClick={() => setSelectedFocus(opt.key)}
                    className={`rounded-md border px-3 py-1.5 text-xs font-semibold transition-colors disabled:opacity-40 ${
                      advisor.active_focus === opt.key
                        ? 'border-terracotta bg-terracotta-light text-terracotta'
                        : 'border-line bg-white text-ink-secondary hover:text-ink'
                    }`}
                  >
                    {opt.label.split('/')[0].trim()}
                  </button>
                ))}
              </div>
            </div>

            <p className="rounded-md bg-sage-light/60 px-3.5 py-2.5 text-[11px] leading-relaxed text-forest">
              {advisor.disclaimer}
            </p>
          </section>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {advisor.recommended_recipes.map((r) => (
              <article key={r.id} className="surface-card flex flex-col overflow-hidden">
                {r.image_url && (
                  <button
                    type="button"
                    onClick={() => setRecipeModal(r)}
                    className="relative aspect-[16/10] w-full overflow-hidden bg-ivory text-left"
                    aria-label={`Open recipe ${r.title}`}
                  >
                    <img src={r.image_url} alt={r.title} className="h-full w-full object-cover" />
                  </button>
                )}
                <div className="flex flex-1 flex-col p-5">
                  <div className="flex items-center justify-between text-[11px]">
                    <span className="font-bold uppercase tracking-wider text-terracotta">{r.region}</span>
                    <span className="capitalize text-ink-secondary">{r.meal_type.replace(/_/g, ' ')} · {r.prep_minutes}m</span>
                  </div>
                  <h3 className="mt-2 font-serif text-lg font-semibold text-ink">{r.title}</h3>
                  <p className="mt-1 text-xs text-ink-secondary flex-1">{r.cooking_notes || r.portion_description}</p>
                  <div className="mt-3 flex flex-wrap gap-1.5 text-[11px] font-medium text-ink-secondary">
                    <span className="rounded bg-ivory px-2 py-0.5">{r.energy_kcal_per_serving ?? '—'} kcal</span>
                    <span className="rounded bg-sage-light px-2 py-0.5 text-forest">{r.protein_g_per_serving ?? '—'}g P</span>
                    <span className="rounded bg-ivory px-2 py-0.5">{r.carbs_g_per_serving ?? '—'}g C</span>
                    <span className="rounded bg-ivory px-2 py-0.5">{r.fat_g_per_serving ?? '—'}g F</span>
                  </div>
                  <div className="mt-4 flex items-center justify-between border-t border-line pt-3">
                    <button
                      type="button"
                      onClick={() => setRecipeModal(r)}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-ink-secondary hover:text-forest"
                    >
                      <BookOpen className="h-3.5 w-3.5" /> Method
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        logFoodToDiary(r.meal_type === 'mid_morning' || r.meal_type === 'evening_snack' ? r.meal_type : r.meal_type === 'breakfast' ? 'breakfast' : r.meal_type === 'dinner' ? 'dinner' : 'lunch', { recipe_id: r.id });
                        setTab('diary');
                      }}
                      className="text-xs font-semibold text-forest hover:underline"
                    >
                      + Log to Diary
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </div>
      )}

      {/* 1. Daily Food Diary (MyFitnessPal + HealthifyMe inspired) */}
      {tab === 'diary' && diary && (
        <div className="space-y-4">
          {MEAL_SLOTS.map((slot) => {
            const slotEntries = diary.entries.filter((e) => e.meal_slot === slot.key);
            const slotKcal = Math.round(slotEntries.reduce((s, e) => s + e.energy_kcal, 0));
            return (
              <section key={slot.key} className="surface-card p-5">
                <div className="flex items-center justify-between border-b border-line pb-3">
                  <div>
                    <h2 className="font-serif text-xl font-semibold text-ink">{slot.label}</h2>
                    <p className="text-xs font-medium text-ink-secondary">{slotKcal} kcal logged</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setAddSlot(addSlot === slot.key ? null : slot.key)}
                    className="btn-secondary py-1.5 px-3 text-xs"
                  >
                    <Plus className="h-3.5 w-3.5" /> Add Food
                  </button>
                </div>

                {slotEntries.length === 0 ? (
                  <p className="py-3 text-xs text-ink-secondary">Nothing logged for {slot.label.toLowerCase()} yet.</p>
                ) : (
                  <ul className="mt-2 divide-y divide-line">
                    {slotEntries.map((entry) => (
                      <li key={entry.id} className="flex items-center justify-between gap-3 py-2.5 text-sm">
                        <div className="min-w-0">
                          <p className="truncate font-semibold text-ink">{entry.item_name}</p>
                          <p className="text-xs text-ink-secondary">
                            {entry.serving_label} · P {entry.protein_g}g · C {entry.carbs_g}g · F {entry.fat_g}g
                          </p>
                        </div>
                        <div className="flex shrink-0 items-center gap-3">
                          <span className="font-semibold text-ink text-xs">{Math.round(entry.energy_kcal)} kcal</span>
                          <button type="button" onClick={() => removeDiaryEntry(entry.id)} className="text-ink-secondary hover:text-status-error" aria-label="Remove entry">
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </li>
                    ))}
                  </ul>
                )}

                {addSlot === slot.key && (
                  <div className="mt-4 space-y-3 rounded-md border border-forest/25 bg-ivory p-4">
                    <div className="flex flex-col gap-2 sm:flex-row">
                      <div className="relative flex-1">
                        <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-ink-secondary" />
                        <input
                          value={pickerSearch}
                          onChange={(e) => setPickerSearch(e.target.value)}
                          placeholder="Search Indian dishes or staples (e.g. Poha, Moong, Idli)..."
                          className="input-field !pl-10 py-2 text-xs"
                        />
                      </div>
                      <label className="flex items-center gap-2 text-xs font-semibold text-ink">
                        Servings:
                        <input
                          type="number"
                          min={0.25}
                          max={10}
                          step={0.25}
                          value={servings}
                          onChange={(e) => setServings(e.target.value)}
                          className="input-field w-20 py-1.5 text-xs"
                        />
                      </label>
                    </div>
                    <div className="grid max-h-52 grid-cols-1 gap-2 overflow-y-auto sm:grid-cols-2">
                      {filteredPickerRecipes.slice(0, 6).map((r) => (
                        <button
                          key={r.id}
                          type="button"
                          onClick={() => logFoodToDiary(slot.key, { recipe_id: r.id })}
                          className="flex items-center justify-between rounded border border-line bg-white px-3 py-2 text-left text-xs hover:border-forest"
                        >
                          <span className="truncate font-semibold text-ink pr-2">{r.title}</span>
                          <span className="shrink-0 text-ink-secondary">{r.energy_kcal_per_serving ?? 0} kcal</span>
                        </button>
                      ))}
                      {filteredPickerFoods.slice(0, 6).map((f) => (
                        <button
                          key={f.id}
                          type="button"
                          onClick={() => logFoodToDiary(slot.key, { food_id: f.id })}
                          className="flex items-center justify-between rounded border border-line bg-white px-3 py-2 text-left text-xs hover:border-forest"
                        >
                          <span className="truncate font-semibold text-ink pr-2">{f.name}</span>
                          <span className="shrink-0 text-ink-secondary">{f.nutrients?.energy_kcal ?? 0} kcal</span>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </section>
            );
          })}

          {metrics && (
            <div className="rounded-md border border-line bg-white p-4 text-xs leading-relaxed text-ink-secondary">
              <strong className="text-ink">Adult BMI Context:</strong>{' '}
              {metrics.bmi !== null ? `${metrics.bmi} kg/m² (${metrics.category}). ` : ''}
              {metrics.formula_note}
            </div>
          )}
        </div>
      )}

      {/* 2. Weekly Meal Planner */}
      {tab === 'planner' && (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-1.5">
              {DAYS.map((d, i) => (
                <button
                  key={d}
                  type="button"
                  onClick={() => setSelectedDay(i)}
                  className={`rounded-md border px-3 py-1.5 text-xs font-semibold ${
                    selectedDay === i ? 'border-forest bg-forest-light text-forest' : 'border-line bg-white text-ink-secondary'
                  }`}
                >
                  {d}
                </button>
              ))}
            </div>
            <div className="flex items-center gap-2">
              <select value={dietPref} onChange={(e) => setDietPref(e.target.value)} className="input-field py-1.5 text-xs w-40">
                <option value="vegetarian">Vegetarian</option>
                <option value="vegan">Vegan</option>
                <option value="eggetarian">Eggetarian</option>
                <option value="jain">Jain</option>
                <option value="non_vegetarian">All / Non-Veg</option>
              </select>
              <button type="button" onClick={generatePlan} className="btn-primary py-2 px-4 text-xs">
                <RefreshCw className="h-3.5 w-3.5" /> Generate Week
              </button>
            </div>
          </div>

          {!activePlan ? (
            <div className="surface-card p-10 text-center text-sm text-ink-secondary">
              No active meal plan yet. Choose your preference above and click <strong>Generate Week</strong>.
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {dayMeals.map((item) => (
                <div key={item.id} className="surface-card p-5">
                  <div className="flex items-center justify-between border-b border-line pb-2.5">
                    <span className="text-xs font-bold uppercase tracking-wider text-terracotta">
                      {item.meal_slot.replace(/_/g, ' ')}
                    </span>
                    <div className="flex items-center gap-3">
                      {item.recipe && (
                        <button
                          type="button"
                          onClick={() => setRecipeModal(item.recipe)}
                          className="inline-flex items-center gap-1 text-xs font-semibold text-ink-secondary hover:text-forest"
                        >
                          <BookOpen className="h-3.5 w-3.5" /> Recipe
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() => setSwapItemId(swapItemId === item.id ? null : item.id)}
                        className="text-xs font-semibold text-forest hover:underline"
                      >
                        {swapItemId === item.id ? 'Cancel' : 'Swap'}
                      </button>
                    </div>
                  </div>
                  {item.recipe && (
                    <div className="mt-3">
                      <h3 className="font-serif text-lg font-semibold text-ink">{item.recipe.title}</h3>
                      <p className="mt-1 text-xs text-ink-secondary">
                        {item.recipe.portion_description} · {item.recipe.prep_minutes} min prep
                        {item.recipe.approx_cost_inr ? ` · ~₹${item.recipe.approx_cost_inr}` : ''}
                      </p>
                      <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
                        <div className="flex flex-wrap gap-1.5 text-[11px] font-medium text-ink-secondary">
                          <span className="rounded bg-ivory px-2 py-0.5 capitalize">{item.recipe.dietary_type}</span>
                          {item.recipe.energy_kcal_per_serving && (
                            <span className="rounded bg-ivory px-2 py-0.5">~{item.recipe.energy_kcal_per_serving} kcal</span>
                          )}
                          {item.recipe.protein_g_per_serving && (
                            <span className="rounded bg-sage-light px-2 py-0.5 text-forest">{item.recipe.protein_g_per_serving}g protein</span>
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() => {
                            logFoodToDiary(item.meal_slot, { recipe_id: item.recipe!.id });
                            setTab('diary');
                          }}
                          className="text-xs font-semibold text-forest hover:underline"
                        >
                          + Log to Diary
                        </button>
                      </div>
                    </div>
                  )}
                  {swapItemId === item.id && (
                    <div className="mt-4 border-t border-line pt-3">
                      <div className="max-h-40 overflow-y-auto space-y-1.5">
                        {recipes.map((r) => (
                          <button
                            key={r.id}
                            type="button"
                            onClick={() => swapMeal(item.id, r.id)}
                            className="w-full rounded border border-line bg-ivory px-3 py-2 text-left text-xs font-medium hover:border-forest hover:bg-white"
                          >
                            {r.title} <span className="text-ink-secondary">({r.meal_type.replace(/_/g, ' ')})</span>
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 3. Indian Food Database */}
      {tab === 'foods' && (
        <div className="space-y-4">
          <div className="relative max-w-md">
            <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-ink-secondary" />
            <input
              type="search"
              value={foodSearch}
              onChange={(e) => setFoodSearch(e.target.value)}
              placeholder="Search Indian foods (e.g. Ragi, Moong, Palak)..."
              className="input-field !pl-10"
            />
          </div>
          <div className="surface-card overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-line bg-ivory text-xs uppercase text-ink-secondary">
                <tr>
                  <th className="px-4 py-3 font-bold">Food Item</th>
                  <th className="px-4 py-3 font-bold">Serving</th>
                  <th className="px-4 py-3 font-bold">Energy</th>
                  <th className="px-4 py-3 font-bold">Protein</th>
                  <th className="px-4 py-3 font-bold">Carbs</th>
                  <th className="px-4 py-3 font-bold">Fiber</th>
                  <th className="px-4 py-3 font-bold">Quick Log</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {foods.map((f) => (
                  <tr key={f.id}>
                    <td className="px-4 py-3">
                      <p className="font-semibold text-ink">{f.name}</p>
                      {f.hindi_name && <p className="text-xs text-ink-secondary">{f.hindi_name}</p>}
                    </td>
                    <td className="px-4 py-3 text-xs text-ink-secondary">{f.serving_label}</td>
                    <td className="px-4 py-3 text-xs font-medium">{f.nutrients?.energy_kcal ?? '—'} kcal</td>
                    <td className="px-4 py-3 text-xs font-medium">{f.nutrients?.protein_g ?? '—'} g</td>
                    <td className="px-4 py-3 text-xs font-medium">{f.nutrients?.carbs_g ?? '—'} g</td>
                    <td className="px-4 py-3 text-xs font-medium">{f.nutrients?.fiber_g ?? '—'} g</td>
                    <td className="px-4 py-3 text-xs">
                      <button
                        type="button"
                        onClick={() => {
                          logFoodToDiary('lunch', { food_id: f.id });
                          setTab('diary');
                        }}
                        className="font-semibold text-forest hover:underline"
                      >
                        + Add
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-[11px] text-ink-secondary">
            Values are approximate household reference estimates aligned with public ICMR-NIN Indian Food Composition Tables (IFCT 2017) guidance.
          </p>
        </div>
      )}

      {/* 4. Grocery Lists */}
      {tab === 'grocery' && (
        <div className="space-y-4">
          {groceries.length === 0 ? (
            <div className="surface-card p-8 text-center text-sm text-ink-secondary">
              No grocery lists yet. Generate a meal plan, then click <strong>Generate Grocery List</strong> above.
            </div>
          ) : (
            groceries.map((gl) => (
              <div key={gl.id} className="surface-card p-6">
                <h2 className="font-serif text-xl font-semibold text-ink">{gl.title}</h2>
                <ul className="mt-4 grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
                  {gl.items.map((it) => (
                    <li key={it.id}>
                      <label className="flex cursor-pointer items-center gap-2.5 rounded-md border border-line px-3 py-2 text-sm hover:bg-ivory">
                        <input type="checkbox" checked={it.checked} onChange={() => toggleGrocery(it.id, it.checked)} />
                        <span className={it.checked ? 'flex-1 text-ink-secondary line-through' : 'flex-1 font-medium text-ink'}>
                          {it.item_name}
                        </span>
                        <span className="text-xs text-ink-secondary">{it.quantity_label}</span>
                      </label>
                    </li>
                  ))}
                </ul>
              </div>
            ))
          )}
        </div>
      )}

      {/* Satvic-style Step-by-Step Recipe Modal */}
      {recipeModal && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-ink/50 p-4 pb-20 sm:p-6 lg:pb-6"
          onClick={() => setRecipeModal(null)}
          role="dialog"
          aria-modal="true"
          aria-labelledby="recipe-modal-title"
        >
          <div className="surface-card max-h-[82vh] w-full max-w-xl overflow-y-auto overflow-hidden p-0 shadow-xl lg:max-h-[88vh]" onClick={(e) => e.stopPropagation()}>
            {recipeModal.image_url && (
              <div className="relative aspect-[16/9] w-full overflow-hidden bg-ivory">
                <img src={recipeModal.image_url} alt={recipeModal.title} className="h-full w-full object-cover" />
                <button
                  type="button"
                  onClick={() => setRecipeModal(null)}
                  className="absolute right-3 top-3 rounded-full bg-white/95 p-1.5 text-ink shadow hover:bg-white"
                  aria-label="Close recipe"
                >
                  <X className="h-4 w-4" />
                </button>
                <span className="absolute bottom-3 left-3 rounded bg-forest/90 px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-white">
                  {recipeModal.region} · {recipeModal.meal_type.replace(/_/g, ' ')}
                </span>
              </div>
            )}
            <div className="p-6 sm:p-7">
              <div className="flex items-start justify-between gap-4 border-b border-line pb-4">
                <div>
                  {!recipeModal.image_url && (
                    <p className="text-xs font-bold uppercase tracking-wider text-terracotta capitalize">{recipeModal.meal_type.replace(/_/g, ' ')}</p>
                  )}
                  <h3 id="recipe-modal-title" className="font-serif text-2xl font-semibold text-ink">{recipeModal.title}</h3>
                  <p className="mt-1.5 text-xs text-ink-secondary">
                    {recipeModal.portion_description} · {recipeModal.prep_minutes} min prep · ~{recipeModal.energy_kcal_per_serving ?? '—'} kcal
                  </p>
                </div>
                {!recipeModal.image_url && (
                  <button type="button" onClick={() => setRecipeModal(null)} className="rounded p-1 text-ink-secondary hover:bg-ivory" aria-label="Close recipe">
                    <X className="h-5 w-5" />
                  </button>
                )}
              </div>
              {recipeModal.ingredients && recipeModal.ingredients.length > 0 && (
                <div className="mt-5">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-forest">Ingredients</h4>
                  <ul className="mt-2 grid grid-cols-1 gap-1.5 text-xs text-ink sm:grid-cols-2">
                    {recipeModal.ingredients.map((ing, i) => (
                      <li key={i}>• {ing.name} ({ing.quantity} {ing.unit})</li>
                    ))}
                  </ul>
                </div>
              )}
              {recipeModal.instructions && recipeModal.instructions.length > 0 && (
                <div className="mt-5">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-forest">Method</h4>
                  <ol className="mt-2 space-y-2 text-sm leading-relaxed text-ink-secondary">
                    {recipeModal.instructions.map((step, i) => (
                      <li key={i}><strong className="text-ink">{i + 1}.</strong> {step}</li>
                    ))}
                  </ol>
                </div>
              )}
              {recipeModal.cooking_notes && (
                <p className="mt-5 rounded-md bg-sage-light/60 p-3 text-xs text-forest">{recipeModal.cooking_notes}</p>
              )}
              <div className="mt-6 flex items-center justify-end gap-3 border-t border-line pt-4">
                <button type="button" onClick={() => setRecipeModal(null)} className="btn-secondary px-4 py-2 text-xs">
                  Close
                </button>
                <button
                  type="button"
                  onClick={() => {
                    const r = recipeModal;
                    setRecipeModal(null);
                    logFoodToDiary(
                      r.meal_type === 'mid_morning' || r.meal_type === 'evening_snack'
                        ? r.meal_type
                        : r.meal_type === 'breakfast'
                        ? 'breakfast'
                        : r.meal_type === 'dinner'
                        ? 'dinner'
                        : 'lunch',
                      { recipe_id: r.id }
                    );
                    setTab('diary');
                  }}
                  className="btn-primary px-4 py-2 text-xs"
                >
                  + Log to Today&apos;s Diary
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
      {/* Add Custom Recipe Modal */}
      {showAddRecipe && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-ink/50 p-4 pb-20 sm:p-6 lg:pb-6"
          onClick={() => setShowAddRecipe(false)}
          role="dialog"
          aria-modal="true"
          aria-labelledby="add-recipe-title"
        >
          <form
            onSubmit={submitCustomRecipe}
            onClick={(e) => e.stopPropagation()}
            className="surface-card max-h-[82vh] w-full max-w-2xl overflow-y-auto p-6 shadow-xl sm:p-7 space-y-4 lg:max-h-[88vh]"
          >
            <div className="flex items-start justify-between gap-4 border-b border-line pb-3">
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-forest">Personal Recipe Book</p>
                <h2 id="add-recipe-title" className="mt-0.5 font-serif text-2xl font-semibold text-ink">Add Your Own Recipe</h2>
              </div>
              <button type="button" onClick={() => setShowAddRecipe(false)} className="rounded p-1 text-ink-secondary hover:bg-ivory" aria-label="Close">
                <X className="h-5 w-5" />
              </button>
            </div>

            {recipeError && <div className="rounded-md border border-status-error/30 bg-red-50 px-3 py-2 text-xs text-status-error">{recipeError}</div>}

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <label className="block text-xs font-semibold text-ink sm:col-span-2">
                Recipe Title
                <input required minLength={3} value={newRecipe.title} onChange={(e) => setNewRecipe({ ...newRecipe, title: e.target.value })} placeholder="e.g. Besan & Lauki Chilla" className="input-field mt-1 text-sm" />
              </label>
              <label className="block text-xs font-semibold text-ink">
                Meal Slot
                <select value={newRecipe.meal_type} onChange={(e) => setNewRecipe({ ...newRecipe, meal_type: e.target.value })} className="input-field mt-1 text-xs">
                  <option value="breakfast">Breakfast</option>
                  <option value="mid_morning">Mid-Morning / Drink</option>
                  <option value="lunch">Lunch</option>
                  <option value="evening_snack">Evening Snack</option>
                  <option value="dinner">Dinner</option>
                </select>
              </label>
              <label className="block text-xs font-semibold text-ink">
                Diet Type
                <select value={newRecipe.dietary_type} onChange={(e) => setNewRecipe({ ...newRecipe, dietary_type: e.target.value })} className="input-field mt-1 text-xs">
                  <option value="vegan">Vegan</option>
                  <option value="vegetarian">Vegetarian</option>
                  <option value="jain">Jain</option>
                  <option value="eggetarian">Eggetarian</option>
                  <option value="non_vegetarian">Non-Vegetarian</option>
                </select>
              </label>
              <label className="block text-xs font-semibold text-ink">
                Region / Cuisine
                <input value={newRecipe.region} onChange={(e) => setNewRecipe({ ...newRecipe, region: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
              <label className="block text-xs font-semibold text-ink">
                Traditional Classification
                <select value={newRecipe.traditional_guna} onChange={(e) => setNewRecipe({ ...newRecipe, traditional_guna: e.target.value })} className="input-field mt-1 text-xs">
                  <option value="satvik">Satvik</option>
                  <option value="rajsik">Rajsik</option>
                  <option value="tamsik">Tamsik</option>
                </select>
              </label>
              <label className="block text-xs font-semibold text-ink">
                Portion Description
                <input value={newRecipe.portion_description} onChange={(e) => setNewRecipe({ ...newRecipe, portion_description: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
              <label className="block text-xs font-semibold text-ink">
                Prep Time (minutes)
                <input type="number" min={1} max={360} value={newRecipe.prep_minutes} onChange={(e) => setNewRecipe({ ...newRecipe, prep_minutes: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
            </div>

            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <label className="block text-xs font-semibold text-ink">kcal / serving
                <input type="number" min={0} value={newRecipe.energy_kcal_per_serving} onChange={(e) => setNewRecipe({ ...newRecipe, energy_kcal_per_serving: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
              <label className="block text-xs font-semibold text-ink">Protein (g)
                <input type="number" min={0} step={0.5} value={newRecipe.protein_g_per_serving} onChange={(e) => setNewRecipe({ ...newRecipe, protein_g_per_serving: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
              <label className="block text-xs font-semibold text-ink">Carbs (g)
                <input type="number" min={0} step={0.5} value={newRecipe.carbs_g_per_serving} onChange={(e) => setNewRecipe({ ...newRecipe, carbs_g_per_serving: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
              <label className="block text-xs font-semibold text-ink">Fat (g)
                <input type="number" min={0} step={0.5} value={newRecipe.fat_g_per_serving} onChange={(e) => setNewRecipe({ ...newRecipe, fat_g_per_serving: e.target.value })} className="input-field mt-1 text-xs" />
              </label>
            </div>

            <div>
              <p className="text-xs font-semibold text-ink mb-2">Choose Cover Photo</p>
              <div className="grid grid-cols-5 gap-2">
                {PRESET_RECIPE_PHOTOS.map((p) => (
                  <button
                    key={p.url}
                    type="button"
                    onClick={() => setNewRecipe({ ...newRecipe, image_url: p.url })}
                    className={`overflow-hidden rounded border-2 ${newRecipe.image_url === p.url ? 'border-forest' : 'border-transparent'}`}
                    title={p.label}
                  >
                    <img src={p.url} alt={p.label} className="aspect-[16/10] w-full object-cover" />
                  </button>
                ))}
              </div>
            </div>

            <label className="block text-xs font-semibold text-ink">
              Ingredients (one per line: Name, Quantity, Unit)
              <textarea required rows={3} value={newRecipe.ingredientsText} onChange={(e) => setNewRecipe({ ...newRecipe, ingredientsText: e.target.value })} className="input-field mt-1 text-xs font-mono" />
            </label>

            <label className="block text-xs font-semibold text-ink">
              Method Steps (one step per line)
              <textarea required rows={3} value={newRecipe.stepsText} onChange={(e) => setNewRecipe({ ...newRecipe, stepsText: e.target.value })} className="input-field mt-1 text-xs" />
            </label>

            <label className="block text-xs font-semibold text-ink">
              Short Note (optional)
              <input value={newRecipe.cooking_notes} onChange={(e) => setNewRecipe({ ...newRecipe, cooking_notes: e.target.value })} placeholder="e.g. Great oil-free tiffin option" className="input-field mt-1 text-xs" />
            </label>

            <div className="flex items-center justify-end gap-2 border-t border-line pt-4">
              <button type="button" onClick={() => setShowAddRecipe(false)} className="btn-secondary px-4 py-2 text-xs">Cancel</button>
              <button type="submit" className="btn-primary px-5 py-2 text-xs">Save Recipe</button>
            </div>
          </form>
        </div>
      )}

    </div>
  );
}

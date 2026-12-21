# Dataset Audit — `rag_ready_chunks.txt`

**File audited:** `c:\Users\vashu\Downloads\rag_ready_chunks.txt`  
**Total lines:** 14,000

## 1. Structure Discovered

| Section | Lines | Count | Fields |
|---|---|---|---|
| `[Diet Chunk]` | 1 – 1,000 | 1,000 | Age, Sex, BMI, Disease (`None`, `Obesity`, `Diabetes`, `Hypertension`), Severity, Activity Level (`Sedentary`, `Moderate`, `Active`), Caloric intake, Blood pressure, Glucose, Preferred cuisine (`Indian`, `Chinese`, `Italian`, `Mexican`), Diet recommendation (`Balanced`, `Low_Carb`, `Low_Sodium`) |
| `[Mental Health Chunk]` | 1,001 – 4,000 | 3,000 | Country, Age, Sex, Diet type, Exercise level, Sleep hours, Stress level, Condition (`None`, `Anxiety`, `Depression`, `PTSD`, `Bipolar`), Work hours/week, Screen time, Happiness score |
| `[Nutrition Chunk]` | 4,001 – 14,000 | 10,000 | Food name, Category, kcal, Protein, Carbs, Fat, Fiber, Sugars, Sodium, Cholesterol, Meal slot |

## 2. Critical Data Quality Findings (Why Raw Rows Were NOT Imported)

The file contains **randomly generated synthetic Kaggle-style rows** with severe physiological and nutritional impossibilities:

- **`[Diet Chunk]` contradictions:**
  - Line 8: `BMI: 14.7, Disease: Diabetes (Severity: Severe)`
  - Line 48: `BMI: 15.0, Disease: Obesity (Severity: Severe)`
  - Line 104: `BMI: 13.3, Disease: Obesity (Severity: Mild)`
  - Line 132: `18 yrs, Disease: None (Severity: Severe)`
- **`[Mental Health Chunk]` contradictions:**
  - Line 1014: `sleeps 5.3 hrs, stress: High, Bipolar, happiness score: 9.8`
  - Line 3994: `sleeps 4.6 hrs, stress: Moderate, Condition: None, happiness score: 1.1`
- **`[Nutrition Chunk]` corrupted macro values:**
  - Line 13981: **`Water (Beverages) has 523 kcal, 1.6g protein, 65.6g carbs, 22.8g fat, 48.5g sugars, 257mg cholesterol`**
  - Line 5000: **`Apple (Fruits) has 28.5g protein, 38.4g fat, 262mg cholesterol`**
  - Line 4998: **`Green Tea (Beverages) has 397 kcal, 40.7g protein`**

Injecting these raw chunks into Swastha Assist's Food Database or RAG retriever would display dangerously wrong nutrition facts and medically incoherent recommendations.

## 3. How Swastha Assist Safely Uses the Dataset's Valuable Design

Instead of importing corrupted raw rows, Swastha Assist extracts the **valuable product taxonomy and user-facing features**:

1. **Multi-Cuisine Preference Selector** (`Indian`, `Chinese`, `Italian`, `Mexican`, adapted for practical home kitchens)
2. **Evidence-Aligned Diet Focus Advisor** (`Balanced`, `Lower-Carb / Glycemic-Aware`, `Lower-Sodium / Heart-Friendly`) driven by transparent deterministic rules and the user's real adult profile + Health Card conditions (with strict minor safeguards)
3. **Curated Realistic Recipes** across all 4 cuisines (added idempotently to `recipes` with realistic household nutrient approximations — never the randomized numbers)
4. **Mental Wellness Lifestyle Dimensions** (sleep duration, work hours, screen habits, exercise, and stress awareness) reflected in the Health Assessments & Overview analytics.

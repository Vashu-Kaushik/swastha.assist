"""Curated, errata-corrected, safety-filtered educational reference data derived from
classical Charaka Samhita (Volume I themes: Sutrasthana, Nidanasthana, Vimanasthana,
Sarirasthana, Indriyasthana, Cikitsisthana, Kalpasthana, Siddhisthana).

IMPORTANT:
- All descriptions are freshly paraphrased educational summaries with classical sutra
  citations — NO verbatim copyrighted edition prose is redistributed.
- Unsafe mineral/metal preparations (bhasmas, realgar, orpiment, copper sulfate, mercury),
  vesicants (bhallataka), drastic evacuatives (Kalpasthana), death-prediction signs
  (Indriyasthana), sex-selection (pumsavana), alcohol prescriptions, raw animal-tissue
  remedies, and dated caste/gender statements are intentionally EXCLUDED.
- Historical/cultural wellness education only — NOT medical advice, diagnosis, or dosing.
"""
from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

HEALTH_DISCLAIMER = (
    "Historical & cultural preventive wellness education only — not medical advice, "
    "diagnosis, prescription, or dosage guidance. Traditional concepts do not replace "
    "qualified healthcare professionals or evidence-based clinical nutrition."
)

EDITION_SCOPE = {
    "treatise": "Charaka Samhita (Classical Ayurvedic Compendium)",
    "source_analyzed": "Volume I reference structure (Sutrasthana–Siddhisthana overview; 621 pp. handbook study)",
    "volume_ii_status": "Volume II (Specific Diseases) was not included in the uploaded files and is therefore outside scope.",
    "licensing_note": (
        "All entries in Swastha Assist are freshly paraphrased summaries mapped to classical sutra "
        "citations (Su, Ni, Vi, Sa, In, Ci, Ka, Si). No verbatim text from the copyrighted 2002/2003 "
        "study handbook (ed. Gabriel Van Loon; P. V. Sharma translation credit) is republished here."
    ),
    "health_disclaimer": HEALTH_DISCLAIMER,
}

# Corrected from p. 10 (which misprinted Ni = 18 totaling 130) vs pp. 103–106 (total = 120)
EIGHT_STHANAS: List[dict] = [
    {"code": "Su", "name": "Sutrasthana", "chapters": 30, "focus": "Foundational principles, daily & seasonal living, food groups, dietetics, and preventive health"},
    {"code": "Ni", "name": "Nidanasthana", "chapters": 8, "focus": "Classical disease causation and diagnostic framework (corrected from p. 10 typo listing 18)"},
    {"code": "Vi", "name": "Vimanasthana", "chapters": 8, "focus": "Proportion, digestion (Agni), diet variables, patient assessment, and reasoning"},
    {"code": "Sa", "name": "Sarirasthana", "chapters": 8, "focus": "Embryology, classical anatomy, mind-body interplay, and mental qualities"},
    {"code": "In", "name": "Indriyasthana", "chapters": 12, "focus": "Historical prognosis & terminal-sign treatise (excluded from user-facing predictions)"},
    {"code": "Ci", "name": "Cikitsisthana", "chapters": 30, "focus": "Therapeutics, Rasayana rejuvenation, behavioral ethics, and clinical timing"},
    {"code": "Ka", "name": "Kalpasthana", "chapters": 12, "focus": "Classical evacuative preparations (excluded from DIY guidance for safety)"},
    {"code": "Si", "name": "Siddhisthana", "chapters": 12, "focus": "Clinical completion protocols for supervised Panchakarma (educational overview only)"},
]

ERRATA_CORRECTED: List[dict] = [
    {"location": "p. 10 Sutra Key", "issue": "Nidanasthana listed as 18 chapters (sum 130).", "fix": "Corrected to 8 chapters (120 total) per pp. 103–106."},
    {"location": "p. 20 Twenty Gunas Table", "issue": "Sanskrit column shifted vertically relative to English column.", "fix": "Re-aligned all 10 Sanskrit–English opposite pairs accurately."},
    {"location": "p. 26 Sweet Taste Elements", "issue": "Madhura listed water only, omitting earth.", "fix": "Corrected to Earth + Water (Prithvi + Ap)."},
    {"location": "p. 545–548 Mahakashayas", "issue": "Overview lists 50 categories; Group VIII detail omits anti-tussive (#36).", "fix": "Documented transparently (49 listed details + 1 noted omission)."},
    {"location": "p. 614 Gruel Label", "issue": "Laghu Pancamula herbs mislabeled as Brhat Pancamula.", "fix": "Aligned with the p. 615 correction (Laghu = 5 smaller roots)."},
    {"location": "pp. 388, 447, 455, 474, 565, 601", "issue": "OCR/unit typos ('800 liters', '0 gm', 'pasrta', 'Ai12', '1.3' quarter mislabel).", "fix": "Excluded raw clinical dosing/unit recipes entirely from consumer tools."},
]

EXCLUDED_FOR_SAFETY: List[dict] = [
    {"category": "Toxic Minerals, Metals & Vesicants", "reason": "Classical references to realgar, orpiment, copper sulfate, mercury, metal bhasmas, and bhallataka carry severe toxicity risks."},
    {"category": "DIY Cleansing & Evacuatives (Kalpasthana)", "reason": "Potent emetics/purgatives and medicated enemas require licensed supervision — never self-administration."},
    {"category": "Fatal-Sign Predictions (Indriyasthana)", "reason": "Historical omens and death-timing signs are inappropriate and potentially harmful in a wellness app."},
    {"category": "Sex Selection & Dated Social Norms", "reason": "Pumsavana sex-selection rituals and archaic gender/caste hierarchies are excluded as unethical and outdated."},
    {"category": "Alcohol, Raw Animal Fluids & Unverified Cures", "reason": "Wine prescriptions, raw animal blood/bile/excrement formulas, and disease-cure claims conflict with modern safety standards."},
    {"category": "Self-Diagnosis & Automated Dosing", "reason": "No constitutional quiz diagnoses illness, no weight-based or herb-based dosing is calculated automatically."},
]

# --- SECTION 1: PRINCIPLES ---

THREE_DOSHAS: List[dict] = [
    {
        "name": "Vata",
        "sanskrit": "वात",
        "elements": "Space (Akasha) + Air (Vayu)",
        "citation": "Su1#59, Vi8#98",
        "qualities": ["Dry", "Light", "Cold", "Mobile", "Subtle", "Rough"],
        "normal_role": "Traditionally associated with movement, breathing rhythm, circulation, nerve signaling, and elimination.",
        "imbalance_cues": "Described classically as restlessness, irregular appetite or sleep, dryness, stiffness, or mental scatter.",
        "lifestyle_balance": "Warm, freshly cooked, lightly oiled meals; predictable sleep/wake routines; calm pacing and gentle grounding movement.",
    },
    {
        "name": "Pitta",
        "sanskrit": "पित्त",
        "elements": "Fire (Agni) + Water (Ap)",
        "citation": "Su1#60, Vi8#97",
        "qualities": ["Hot", "Sharp", "Light", "Slightly oily", "Liquid"],
        "normal_role": "Traditionally associated with digestion, body warmth, visual perception, metabolism, and focused drive.",
        "imbalance_cues": "Described classically as overheating, irritability, strong hunger/thirst, or sensitivity to spicy/sour foods and midday heat.",
        "lifestyle_balance": "Cooling, moderately spiced fresh foods; unhurried meals; shade/hydration in summer; deliberate downtime to prevent burnout.",
    },
    {
        "name": "Kapha",
        "sanskrit": "कफ",
        "elements": "Water (Ap) + Earth (Prithvi)",
        "citation": "Su1#61, Vi8#96",
        "qualities": ["Heavy", "Slow", "Cold", "Smooth", "Soft", "Stable"],
        "normal_role": "Traditionally associated with structural cohesion, joint lubrication, calm endurance, patience, and resilience.",
        "imbalance_cues": "Described classically as heaviness, sluggishness, oversleeping, congestion, or resistance to change.",
        "lifestyle_balance": "Light, warm, fiber-rich meals with culinary spices; brisk daily movement; early waking; variety and sunlight exposure.",
    },
]

# PROPERLY ALIGNED 10 pairs / 20 Gunas (fixes PDF p. 20 shifted column!)
TWENTY_GUNAS_CORRECTED: List[dict] = [
    {"pair": 1, "sanskrit_a": "Guru", "english_a": "Heavy", "sanskrit_b": "Laghu", "english_b": "Light"},
    {"pair": 2, "sanskrit_a": "Manda", "english_a": "Slow / Dull", "sanskrit_b": "Tikshna", "english_b": "Sharp"},
    {"pair": 3, "sanskrit_a": "Shita", "english_a": "Cold", "sanskrit_b": "Ushna", "english_b": "Hot"},
    {"pair": 4, "sanskrit_a": "Snigdha", "english_a": "Unctuous / Moist", "sanskrit_b": "Ruksha", "english_b": "Dry / Rough"},
    {"pair": 5, "sanskrit_a": "Slakshna", "english_a": "Smooth", "sanskrit_b": "Khara", "english_b": "Coarse"},
    {"pair": 6, "sanskrit_a": "Sandra", "english_a": "Dense / Solid", "sanskrit_b": "Drava", "english_b": "Liquid"},
    {"pair": 7, "sanskrit_a": "Mridu", "english_a": "Soft", "sanskrit_b": "Kathina", "english_b": "Hard"},
    {"pair": 8, "sanskrit_a": "Sthira", "english_a": "Stable", "sanskrit_b": "Sara", "english_b": "Mobile / Flowing"},
    {"pair": 9, "sanskrit_a": "Sukshma", "english_a": "Subtle / Minute", "sanskrit_b": "Sthula", "english_b": "Gross"},
    {"pair": 10, "sanskrit_a": "Vishada", "english_a": "Clear / Non-slimy", "sanskrit_b": "Picchila", "english_b": "Cloudy / Slimy"},
]

FIVE_MAHABHUTAS: List[dict] = [
    {"element": "Akasha (Space / Ether)", "sense": "Hearing (Ear)", "qualities": "Light, subtle, clear, spacious"},
    {"element": "Vayu (Air)", "sense": "Touch (Skin)", "qualities": "Dry, light, cold, mobile, rough"},
    {"element": "Agni / Tejas (Fire)", "sense": "Sight (Eye)", "qualities": "Hot, sharp, light, dry, radiant"},
    {"element": "Ap / Jala (Water)", "sense": "Taste (Tongue)", "qualities": "Liquid, moist, cold, smooth, soft"},
    {"element": "Prithvi (Earth)", "sense": "Smell (Nose)", "qualities": "Heavy, dense, stable, solid, firm"},
]

# Verified against p. 29 (Su1#66, Vi1#6); corrected Sweet elements to Earth + Water (p. 26 fix)
SIX_RASAS: List[dict] = [
    {
        "rasa": "Madhura",
        "english": "Sweet",
        "elements": "Earth + Water",
        "pacifies": ["Vata", "Pitta"],
        "aggravates": ["Kapha"],
        "everyday_examples": "Whole grains, ripe fruits, milk, dates, moong dal",
        "moderation_note": "Traditionally nourishing in moderation; excess linked with heaviness and sluggishness.",
    },
    {
        "rasa": "Amla",
        "english": "Sour",
        "elements": "Earth + Fire",
        "pacifies": ["Vata"],
        "aggravates": ["Pitta", "Kapha"],
        "everyday_examples": "Lime, tamarind, amla, kokum, fresh curd",
        "moderation_note": "Brightens appetite in modest culinary amounts; excess may irritate acidity.",
    },
    {
        "rasa": "Lavana",
        "english": "Salty",
        "elements": "Water + Fire",
        "pacifies": ["Vata"],
        "aggravates": ["Pitta", "Kapha"],
        "everyday_examples": "Rock salt (sendha namak), culinary sea salt",
        "moderation_note": "One of Charaka's 3 substances not to overuse; modern guidance limits excess sodium for heart/BP health.",
    },
    {
        "rasa": "Katu",
        "english": "Pungent",
        "elements": "Fire + Air",
        "pacifies": ["Kapha"],
        "aggravates": ["Vata", "Pitta"],
        "everyday_examples": "Ginger, black pepper, cumin, mild chili, garlic",
        "moderation_note": "Adds warmth and flavor; excess sharp spice can irritate digestion.",
    },
    {
        "rasa": "Tikta",
        "english": "Bitter",
        "elements": "Air + Space",
        "pacifies": ["Pitta", "Kapha"],
        "aggravates": ["Vata"],
        "everyday_examples": "Karela (bitter gourd), methi leaves, turmeric, neem leaves (culinary)",
        "moderation_note": "Balances overly rich or sweet plates in small culinary portions.",
    },
    {
        "rasa": "Kashaya",
        "english": "Astringent",
        "elements": "Air + Earth",
        "pacifies": ["Pitta", "Kapha"],
        "aggravates": ["Vata"],
        "everyday_examples": "Pomegranate peel/seeds, raw banana, pulses, green tea, turmeric",
        "moderation_note": "Provides drying, crisp contrast; balance with warm, moist foods.",
    },
]

FOUR_AGNI_TYPES: List[dict] = [
    {"type": "Sama Agni (Regular / Balanced)", "dosha_link": "Balanced V-P-K", "description": "Steady, predictable digestion that responds normally to regular meal rhythms.", "citation": "Vi6#12"},
    {"type": "Tikshna Agni (Intense)", "dosha_link": "Pitta-leaning", "description": "Strong, rapid hunger that traditionally benefits from cooling, unhurried, non-excessively spicy meals.", "citation": "Vi6#12"},
    {"type": "Manda Agni (Mild / Slow)", "dosha_link": "Kapha-leaning", "description": "Slower, gentler digestive pace; traditionally supported by warm, lighter, freshly cooked foods.", "citation": "Vi6#12"},
    {"type": "Vishama Agni (Irregular)", "dosha_link": "Vata-leaning", "description": "Fluctuating appetite from meal to meal; traditionally steadied by consistent timings and warm comfort meals.", "citation": "Vi6#12"},
]

SEVEN_DHATUS: List[dict] = [
    {"order": 1, "name": "Rasa", "english": "Nutrient fluid / plasma", "note": "First nourishing layer classically linked to hydration and freshness."},
    {"order": 2, "name": "Rakta", "english": "Blood tissue", "note": "Vitality and oxygen-carrying nourishment (modern metaphor)."},
    {"order": 3, "name": "Mamsa", "english": "Muscle tissue", "note": "Strength, posture, and daily movement capacity."},
    {"order": 4, "name": "Meda", "english": "Adipose / lipid tissue", "note": "Insulation, energy reserves, and smooth lubrication."},
    {"order": 5, "name": "Asthi", "english": "Bone tissue", "note": "Structural framework and stability."},
    {"order": 6, "name": "Majja", "english": "Marrow & nerve tissue", "note": "Inner resilience and calm coordination."},
    {"order": 7, "name": "Shukra", "english": "Reproductive essence", "note": "Long-term renewal; classically framed as the final tissue link culminating in Ojas (vital resilience)."},
]

LIFE_STAGES: List[dict] = [
    {"stage": "Balya (Childhood & Growth)", "age_span": "Up to ~16 yrs (developing phase to ~30)", "dosha": "Kapha-predominant", "focus": "Growth, nourishment, sleep, play — Swastha Assist strictly disables adult BMI & calorie restriction for minors.", "citation": "Vi8#122"},
    {"stage": "Madhya (Middle / Adult Years)", "age_span": "~30 to 60 yrs", "dosha": "Pitta-predominant", "focus": "Sustaining energy, work-life balance, preventive habits, and steady metabolism.", "citation": "Vi8#122"},
    {"stage": "Jara (Senior Years)", "age_span": "~60+ yrs", "dosha": "Vata-predominant", "focus": "Gentle mobility, warmth, easy-to-digest nourishing meals, fall prevention, and social warmth.", "citation": "Vi8#122"},
]

LAND_CLIMATES: List[dict] = [
    {"name": "Jangala", "climate": "Dry / arid plains", "note": "Classically described as drier, sun-rich, and lighter — favor hydrating, cooling foods in hot months."},
    {"name": "Anupa", "climate": "Marshy / humid coastal", "note": "Classically described as damp and heavy — favor warm, freshly cooked, well-spiced lighter dishes and good ventilation."},
    {"name": "Sadharana", "climate": "Moderate / mixed", "note": "Balanced rainfall and seasonal shifts — adapt gently as weather turns."},
]

# --- SECTION 1/4: 6 SEASONS (RITUCHARYA, Su6 & Su17#114) ---

SIX_SEASONS: List[dict] = [
    {
        "id": "hemanta",
        "sanskrit": "Hemanta",
        "name": "Early Winter",
        "months": [11, 12],
        "month_label": "Mid-Nov – Mid-Jan (Margashirsha–Pausha)",
        "phase": "Visarga (Releasing / Cooling)",
        "dosha_note": "Pitta pacifies; Kapha begins accumulating (Su17#114).",
        "citation": "Su6#9-18",
        "favor": ["Warm, freshly cooked, nourishing meals (whole grains, dals, sesame, moderate ghee)", "Warm water and ginger-spice infusions", "Morning sunlight, oil self-massage (abhyanga), and warm layered clothing"],
        "limit": ["Ice-cold drinks, excessive raw cold salads", "Skipping meals when morning hunger is strong", "Prolonged exposure to harsh cold drafts"],
    },
    {
        "id": "sisira",
        "sanskrit": "Sisira",
        "name": "Late Winter",
        "months": [1, 2],
        "month_label": "Mid-Jan – Mid-Mar (Magha–Phalguna)",
        "phase": "Adana (Receiving / Drying begins)",
        "dosha_note": "Kapha continues to accumulate quietly amid cold dryness.",
        "citation": "Su6#19-21",
        "favor": ["Similar warmth to Early Winter: soups, khichdi, millets, roasted sesame, warm milk with turmeric", "Gentle indoor/outdoor exercise and warm baths", "Draft-free, sunlit living spaces"],
        "limit": ["Overly light, cold, or very dry stale snacks", "Chilled beverages late at night"],
    },
    {
        "id": "vasanta",
        "sanskrit": "Vasanta",
        "name": "Spring",
        "months": [3, 4],
        "month_label": "Mid-Mar – Mid-May (Chaitra–Vaishakha)",
        "phase": "Adana (Receiving / Warming)",
        "dosha_note": "Accumulated Kapha liquifies and peaks — classic time for lightness & movement (Su17#114).",
        "citation": "Su6#22-26",
        "favor": ["Lighter, warm, mildly spiced staples (barley, wheat, moong dal, leafy greens)", "Brisk morning walks, yoga, and regular active routines", "Warm water, light herbal infusions, fresh seasonal produce"],
        "limit": ["Heavy, greasy, overly sweet, or sour dishes", "Long daytime naps that increase sluggishness"],
    },
    {
        "id": "grisma",
        "sanskrit": "Grisma",
        "name": "Summer",
        "months": [5, 6],
        "month_label": "Mid-May – Mid-Jul (Jyeshtha–Ashadha)",
        "phase": "Adana (Peak Solar Heat)",
        "dosha_note": "Kapha pacifies; Vata begins accumulating due to dryness and heat (Su17#114).",
        "citation": "Su6#27-32",
        "favor": ["Hydrating, naturally sweet, cooling whole foods (cucumber, gourd, melons, buttermilk, rice)", "Steady plain water & electrolytes; shaded rest during peak midday heat", "Breathable cotton clothing and gentle evening movement"],
        "limit": ["Excessive salt, sour, fiery chili spices, and alcohol", "Intense outdoor workouts in harsh afternoon sun"],
    },
    {
        "id": "varsa",
        "sanskrit": "Varsa",
        "name": "Monsoon / Rainy Season",
        "months": [7, 8],
        "month_label": "Mid-Jul – Mid-Sep (Shravana–Bhadrapada)",
        "phase": "Visarga (Releasing / Humid)",
        "dosha_note": "Vata vitiates; Pitta begins accumulating; digestion is traditionally gentler (Su17#114).",
        "citation": "Su6#33-40",
        "favor": ["Boiled, filtered, or safely treated warm drinking water", "Freshly cooked light meals: clear vegetable soups, moong dal, steamed veggies, modest ginger", "Strict kitchen hygiene, dry airy clothing, and mosquito/stagnant-water prevention"],
        "limit": ["Untreated street/river water and leafy greens if poorly washed", "Heavy fried snacks, daytime sleeping, and damp cold environments"],
    },
    {
        "id": "sarad",
        "sanskrit": "Sarad",
        "name": "Autumn",
        "months": [9, 10],
        "month_label": "Mid-Sep – Mid-Nov (Ashvina–Kartika)",
        "phase": "Visarga (Releasing / Clear Sun)",
        "dosha_note": "Accumulated Pitta peaks under sudden clear autumn sun; Vata pacifies (Su17#114).",
        "citation": "Su6#41-48",
        "favor": ["Cooling, sweet, lightly bitter seasonal foods (gourds, rice, barley, sweet fruits, coriander, fennel)", "Clean safe drinking water and moderate pacing outdoors", "Calm evenings, moonlight walks, and regular hydration"],
        "limit": ["Excess oil, deep-fried food, heavy sour curd in excess, and prolonged midday sun", "Overly spicy/fermented dishes if prone to acidity"],
    },
]


def get_current_season(today: Optional[date] = None) -> dict:
    d = today or date.today()
    for s in SIX_SEASONS:
        if d.month in s["months"]:
            return s
    return SIX_SEASONS[0]


# --- SECTION 4: HEALTHY LIVING (DINACHARYA, 13 URGES, HABIT CHANGE) ---

DINACHARYA_PRACTICES: List[dict] = [
    {"id": "oral_care", "time_slot": "Morning", "practice": "Brushing & Gentle Tongue Cleaning", "citation": "Su5#71-75", "summary": "Classically emphasizes cleaning teeth and gently scraping the tongue to support oral freshness and taste clarity.", "modern_note": "Complements twice-daily brushing with fluoride toothpaste and dental check-ups."},
    {"id": "water_hygiene", "time_slot": "Morning", "practice": "Clean Face Wash & Hydration", "citation": "Su5#15-20", "summary": "Rinsing eyes/face with clean cool water and hydrating calmly at the start of the day.", "modern_note": "Avoid traditional metallic/mercurial collyriums mentioned in historical verses; use clean water and see an eye specialist if irritated."},
    {"id": "oil_swish", "time_slot": "Morning", "practice": "Gentle Oil Gargle (Gandusha / Kavala)", "citation": "Su5#78-80", "summary": "Optional traditional swishing with a small spoon of warm sesame or coconut oil before spitting cleanly.", "modern_note": "Do not swallow; never replaces brushing, flossing, or clinical dental care."},
    {"id": "abhyanga", "time_slot": "Pre-Bath", "practice": "Warm Oil Self-Massage (Abhyanga)", "citation": "Su5#85-92", "summary": "Brief, gentle application of warm sesame/coconut oil on skin, feet, and shoulders before a warm bath for relaxation.", "modern_note": "Great evening/morning wind-down habit; watch for slippery bathroom floors, especially for seniors."},
    {"id": "exercise", "time_slot": "Morning / Late Afternoon", "practice": "Moderate Exercise (Vyayama)", "citation": "Su7#31-35", "summary": "Stop at light sweat, steady deeper breathing, and feeling energized — avoid pushing to exhaustion, dizziness, or severe strain.", "modern_note": "Classically advises caution when acutely ill, feverish, exhausted, hungry/thirsty, or recovering from injury."},
    {"id": "clean_bathing", "time_slot": "Post-Movement", "practice": "Bathing, Fresh Clothes & Hygiene", "citation": "Su5#93-97", "summary": "Regular bathing, clean breathable clothing, nail trimming, and clean footwear.", "modern_note": "Directly reinforces Swastha Assist's Sanitation & Hygiene Assessment."},
]

EXERCISE_GUIDELINES = {
    "citation": "Su7#31-35",
    "benefits": ["Physical lightness and stamina", "Steadier work capacity", "Comfort and better digestive rhythm"],
    "good_dose_signals": ["Gentle perspiration", "Noticeably deeper but manageable breathing", "Energized feeling without collapse"],
    "overexertion_warning": ["Severe fatigue or dizziness", "Intense thirst or breathlessness", "Joint pain, nausea, or chest discomfort — stop immediately and rest/seek care"],
    "take_it_easy_when": ["Fever, acute illness, or severe exhaustion", "Directly after a very heavy meal or intense hunger/thirst", "Unhealed injury (seek clinician/physio clearance first)"],
}

# Safe modern reframing of Su7#5-24 (NO DIY enemas, bloodletting, wine, or smoking remedies!)
THIRTEEN_NATURAL_URGES: List[dict] = [
    {"urge": "Urination", "citation": "Su7#6-7", "note": "Habitually holding urine can cause discomfort or strain.", "safe_tip": "Use clean washrooms promptly and stay steadily hydrated; consult a doctor for burning or pain."},
    {"urge": "Bowel movement", "citation": "Su7#8-9", "note": "Suppressing bowel urges may contribute to cramping and sluggishness.", "safe_tip": "Include fiber, fluids, gentle walking, and unhurried morning bathroom time."},
    {"urge": "Gas / Flatus", "citation": "Su7#12-13", "note": "Holding gas causes abdominal bloating and pressure.", "safe_tip": "Gentle movement, warm water, and eating slowly help digestion comfort."},
    {"urge": "Sneezing", "citation": "Su7#16-17", "note": "Forcefully stifling sneezes can create head, ear, or neck pressure.", "safe_tip": "Sneeze naturally into your elbow or a clean tissue to protect others."},
    {"urge": "Burping / Belching", "citation": "Su7#18", "note": "Suppressing belching adds chest/upper-stomach discomfort.", "safe_tip": "Eat unhurriedly and avoid carbonated drinks or gulping air."},
    {"urge": "Yawning", "citation": "Su7#19", "note": "Sign of tiredness, stale posture, or need for a short reset.", "safe_tip": "Stretch briefly, get fresh air/light, and check your sleep window."},
    {"urge": "Hunger", "citation": "Su7#20", "note": "Ignoring true hunger leads to fatigue and irritable overeating later.", "safe_tip": "Keep regular meal windows or carry simple fruit/roasted chana snacks."},
    {"urge": "Thirst", "citation": "Su7#21", "note": "Delaying fluids leads to dry throat, headache, and low focus.", "safe_tip": "Sip clean, safe water across the day (track in Swastha Dashboard)."},
    {"urge": "Tears / Emotion", "citation": "Su7#22", "note": "Bottling up grief or emotional stress weighs heavily on mental well-being.", "safe_tip": "Allow safe emotional expression, journal privately, or talk with someone trusted."},
    {"urge": "Sleep / Drowsiness", "citation": "Su7#23", "note": "Fighting sleep chronically impairs attention, safety, and mood.", "safe_tip": "Protect 7–9 hrs night sleep (8–10 for teens); never drive drowsy."},
    {"urge": "Heavy breathing after exertion", "citation": "Su7#24", "note": "Your body's natural recovery signal after effort.", "safe_tip": "Slow down, stand upright, sip water once calm; seek care if chest pain or sudden breathlessness occurs."},
    {"urge": "Vomiting / Nausea reflex", "citation": "Su7#14-15", "note": "The body's protective reflex — do NOT force-induce vomiting yourself.", "safe_tip": "Rest, sip ORS slowly if vomiting occurs, and see a doctor if persistent or severe."},
    {"urge": "Natural reproductive release", "citation": "Su7#10-11", "note": "Listed classically among natural physiological urges.", "safe_tip": "Handled neutrally as part of healthy adult bodily awareness; consult a clinician for pain or discomfort."},
]

GRADUAL_HABIT_CHANGE = {
    "title": "Quarter-Step Habit Change Protocol",
    "citation": "Su7#36-37",
    "summary": "Rather than trying to overhaul your life overnight (which often rebounds), Charaka recommends gently replacing an unhelpful habit in small 1/4 increments while adopting its healthier counterpart at 2–3 day intervals.",
    "steps": [
        {"phase": "Step 1 (Days 1–2)", "fraction": "25%", "action": "Reduce the unhelpful habit by one-quarter and introduce 25% of the supportive replacement."},
        {"phase": "Step 2 (Days 3–5)", "fraction": "50%", "action": "Hold steady, notice comfort, then gently shift halfway once the first step feels natural."},
        {"phase": "Step 3 (Days 6–8)", "fraction": "75%", "action": "Strengthen the new habit across most of the week without guilt if a day slips."},
        {"phase": "Step 4 (Days 9–12+)", "fraction": "100%", "action": "Settle into the sustainable routine calmly so the change lasts long-term."},
    ],
}

MENTAL_REFLECTION_QUALITIES = {
    "title": "Three Mental Qualities (Sattva, Rajas, Tamas) — Reflective Lens Only",
    "citation": "Sa4#36-40",
    "disclaimer": (
        "Classical texts describe 16 mythic archetypes grouped under Sattva (clarity/calm), "
        "Rajas (activity/restlessness), and Tamas (inertia/fatigue). Swastha Assist NEVER "
        "labels users with fixed personality boxes or moral judgments — use these solely as "
        "gentle daily reflection prompts."
    ),
    "qualities": [
        {"name": "Sattva", "meaning": "Clarity, steadiness, compassion, patience, curiosity", "prompt": "What helped me feel clear-headed, kind, or grounded today?"},
        {"name": "Rajas", "meaning": "Drive, energy, ambition — or agitation/hurry when overextended", "prompt": "Where did rushing, stress, or impatience pull my energy away?"},
        {"name": "Tamas", "meaning": "Rest and stillness — or sluggishness/avoidance when prolonged", "prompt": "Am I needing genuine rest right now, or a small step toward gentle momentum?"},
    ],
}

# --- SECTION 4: FOOD WISDOM, VIRUDDHA AHARA & ANUPANA ---

NINE_RULES_OF_EATING: List[dict] = [
    {"order": 1, "rule": "Eat warm, freshly prepared food", "reason": "Supports comfort, flavor, and gentle digestion (vs icy or stale meals).", "citation": "Vi1#24.1"},
    {"order": 2, "rule": "Include moderate healthy fats", "reason": "A modest drizzle of ghee or cooking oil improves palatability and fat-soluble nutrient absorption.", "citation": "Vi1#24.2"},
    {"order": 3, "rule": "Eat in proper quantity", "reason": "Avoid both severe under-eating and uncomfortable stuffing.", "citation": "Vi1#24.3"},
    {"order": 4, "rule": "Wait until the previous meal has digested", "reason": "Constant heavy grazing blurs hunger cues and can cause sluggishness.", "citation": "Vi1#24.4"},
    {"order": 5, "rule": "Favor harmonious food combinations", "reason": "Keep pairings simple and gentle on your stomach.", "citation": "Vi1#24.5"},
    {"order": 6, "rule": "Eat in a calm, clean setting", "reason": "Peaceful surroundings lower hurried stress eating.", "citation": "Vi1#24.6"},
    {"order": 7, "rule": "Do not eat too fast", "reason": "Allows thorough chewing, safe swallowing, and noticing freshness/fullness.", "citation": "Vi1#24.7"},
    {"order": 8, "rule": "Do not eat too slowly", "reason": "Lets food turn cold and blurs satiety timing.", "citation": "Vi1#24.8"},
    {"order": 9, "rule": "Eat mindfully without distraction", "reason": "Set phones and screens aside so you notice taste and natural fullness.", "citation": "Vi1#24.9"},
]

EIGHT_DIET_VARIABLES: List[dict] = [
    {"sanskrit": "Prakriti", "english": "Inherent nature", "meaning": "Some foods are naturally lighter (moong dal) while others are denser (black gram/urad)."},
    {"sanskrit": "Karana", "english": "Processing & cooking", "meaning": "Soaking, steaming, roasting, sprouting, and fermenting change digestibility."},
    {"sanskrit": "Samyoga", "english": "Ingredient pairing", "meaning": "How foods work together in a dish (e.g., dal + rice for complementary amino acids)."},
    {"sanskrit": "Rashi", "english": "Quantity", "meaning": "Both total meal volume and individual ingredient portions matter."},
    {"sanskrit": "Desha", "english": "Region & climate", "meaning": "Seasonal local foods suit regional weather better than heavy out-of-season imports."},
    {"sanskrit": "Kala", "english": "Timing & season", "meaning": "Time of day, season, and current comfort level influence meal choices."},
    {"sanskrit": "Upayogasamstha", "english": "Eating habits", "meaning": "Warmth, pace, calmness, and spacing between meals."},
    {"sanskrit": "Upayokta", "english": "The person (Oka-Satmya)", "meaning": "Individual cultural familiarity, tolerance, and habit adaptability."},
]

STOMACH_THIRD_RULE = {
    "citation": "Vi2#3",
    "solid_pct": 33,
    "liquid_pct": 33,
    "space_pct": 34,
    "description": "A timeless mindful-portion metaphor: leave room in the stomach rather than eating to absolute fullness — roughly one-third solid food, one-third fluids/soupy dishes, and one-third breathing room.",
}

# Curated SAFE plant/dairy/water/condiment/prep taxonomy (no meat, no wine, no toxic entries!)
CLASSICAL_FOOD_TAXONOMY: List[dict] = [
    {"group": "Grains (Sukadhanya)", "item": "Sali / Aged Rice (incl. red rice varieties)", "rasa": "Sweet", "virya": "Cooling", "note": "Traditionally prized as light and easy on digestion when cooked warm (Su27#8-12)."},
    {"group": "Grains (Sukadhanya)", "item": "Yava (Barley)", "rasa": "Sweet–Astringent", "virya": "Cooling", "note": "Lighter whole grain classically favored in spring and warm weather (Su27#19)."},
    {"group": "Grains (Sukadhanya)", "item": "Syamaka / Barnyard & Small Millets", "rasa": "Sweet–Astringent", "virya": "Cooling", "note": "Classically viewed as light, drying, and helpful in Kapha-heavy seasons (Su27#17)."},
    {"group": "Legumes (Samidhanya)", "item": "Mudga (Green/Yellow Moong Dal)", "rasa": "Sweet–Astringent", "virya": "Cooling", "note": "Named classically among the best everyday legumes — gentle and versatile (Su25#38, Su27#23)."},
    {"group": "Legumes (Samidhanya)", "item": "Masura / Canaka (Red Lentil / Chickpea)", "rasa": "Sweet–Astringent", "virya": "Cooling", "note": "Lighter everyday pulses best soaked/cooked well with ginger or cumin (Su27#27-28)."},
    {"group": "Legumes (Samidhanya)", "item": "Masha (Black Gram / Urad Dal)", "rasa": "Sweet", "virya": "Warming", "note": "Denser, nourishing pulse classically eaten in smaller portions or winter seasons (Su27#24)."},
    {"group": "Vegetables (Saka)", "item": "Leafy Greens (Vastuka / Spinach / Amaranth)", "rasa": "Sweet–Astringent", "virya": "Cooling", "note": "Fresh seasonal greens; wash thoroughly, especially during monsoon (Su27#88-98)."},
    {"group": "Vegetables (Saka)", "item": "Bitter Vegetables (Karela, Methi, Patola)", "rasa": "Bitter", "virya": "Cooling", "note": "Classically valued to balance heavy, overly sweet, or oily diets (Su27#96)."},
    {"group": "Fruits (Phala)", "item": "Draksha (Grapes / Raisins)", "rasa": "Sweet", "virya": "Cooling", "note": "Listed among the most wholesome fruits in the Agrya chart (Su25#38, Su27#125)."},
    {"group": "Fruits (Phala)", "item": "Kharjura (Dates)", "rasa": "Sweet", "virya": "Cooling", "note": "Naturally sweet whole fruit used for energy and gentle nourishment (Su27#127)."},
    {"group": "Fruits (Phala)", "item": "Dadima (Pomegranate)", "rasa": "Sweet–Astringent–Sour", "virya": "Balanced", "note": "Appetizing, light seasonal fruit favored widely across cuisines (Su27#141)."},
    {"group": "Herbs & Salads (Harita)", "item": "Fresh Ginger (Ardraka) & Coriander (Dhanyaka)", "rasa": "Pungent / Aromatic", "virya": "Warming / Balanced", "note": "Everyday culinary aromatics paired with meals to brighten taste and comfort (Su27#166-172)."},
    {"group": "Water (Jala)", "item": "Clean Safe Drinking Water (modernized from rainwater/boiled water)", "rasa": "Neutral", "virya": "Cooling (warmed if boiled)", "note": "Charaka emphasizes clean, pure water and boiling during monsoon — always filter/treat water today (Su27#196-216)."},
    {"group": "Dairy (Gorasa)", "item": "Fresh Cow's Milk & Plain Curd (Daytime)", "rasa": "Sweet / Sour (curd)", "virya": "Cooling (curd warming)", "note": "Traditionally enjoyed fresh; avoid curd heavily at night without light pairing (Su7#61-62, Su27#217-225)."},
    {"group": "Dairy (Gorasa)", "item": "Takra (Light Spiced Buttermilk)", "rasa": "Sour–Astringent", "virya": "Balanced", "note": "Churned curd diluted with water and cumin — classically refreshing digestive drink (Su27#229)."},
    {"group": "Sweeteners (Ikshu)", "item": "Raw Honey (Madhu, never heated)", "rasa": "Sweet–Astringent", "virya": "Balanced", "note": "Classically used cool/raw in small amounts; never boil honey and avoid for infants under 1 yr (modern safety)."},
    {"group": "Preparations (Krtanna)", "item": "Peya, Vilepika & Manda (Rice/Moong Gruels)", "rasa": "Sweet", "virya": "Warm", "note": "Progressive light rice/dal broths traditionally used during recovery or gentle digestion (Su27#250-252)."},
    {"group": "Spices & Oils (Aharayogi)", "item": "Sesame Oil, Sendha Namak (Rock Salt) & Dry Ginger", "rasa": "Mixed culinary", "virya": "Warming", "note": "Key everyday Indian kitchen staples — use salt moderately per modern heart-health guidance (Su25#38)."},
]

AGRYA_STAPLES: List[dict] = [
    {"category": "Everyday grain", "traditional_best": "Aged Sali rice / barley / whole grains", "citation": "Su25#38"},
    {"category": "Everyday legume", "traditional_best": "Green/yellow moong dal (Mudga)", "citation": "Su25#38"},
    {"category": "Everyday salt (in moderation)", "traditional_best": "Rock salt (Sendha namak) — keep total sodium moderate", "citation": "Su25#38"},
    {"category": "Everyday fruit", "traditional_best": "Grapes (Draksha), pomegranate, seasonal fruits", "citation": "Su25#38"},
    {"category": "Everyday aromatic / root", "traditional_best": "Fresh ginger (Ardraka)", "citation": "Su25#38"},
    {"category": "Everyday culinary oil", "traditional_best": "Cold-pressed sesame oil & modest cow ghee", "citation": "Su25#38"},
    {"category": "Use sparingly (3 cautions)", "traditional_best": "Salt, strong alkali, and concentrated pippali (long pepper)", "citation": "Su25#38, p. 542"},
]

# Pairing rules for interactive checker (modern evidence transparently separated!)
VIRUDDHA_AHARA_PAIRS: List[dict] = [
    {
        "id": "milk_fish",
        "items": ["milk", "fish"],
        "display": "Milk + Fish",
        "type": "Potency antagonism (Virya Viruddha)",
        "citation": "Su26#82-83",
        "traditional_note": "Classically discouraged as combining cooling milk with warming fish, believed to burden digestion and channels.",
        "modern_note": "No proven toxicity in healthy people without allergies (many cuisines serve fish chowder/sauces), though rich seafood-dairy combos can feel heavy for sensitive stomachs.",
        "severity": "traditional_caution",
    },
    {
        "id": "milk_sour_fruit",
        "items": ["milk", "sour", "citrus", "lemon", "orange", "mango", "berries", "amla", "pomegranate", "tomato"],
        "display": "Milk + Sour Fruits / Citrus",
        "type": "Combination antagonism (Samyoga Viruddha)",
        "citation": "Su26#84",
        "traditional_note": "Traditional texts advise pairing milk mainly with fully sweet fruits (like dates or ripe banana) rather than sour or acidic items.",
        "modern_note": "Acid curdles milk proteins, which is harmless nutritionally (similar to paneer/curd) but can feel uncomfortable for some people's digestion.",
        "severity": "traditional_caution",
    },
    {
        "id": "honey_heated",
        "items": ["honey", "hot", "boiling", "baked", "cooked", "tea", "warm water"],
        "display": "Honey + High Heat / Hot Water",
        "type": "Processing antagonism (Sanskara Viruddha)",
        "citation": "Su26#84",
        "traditional_note": "Charaka strongly cautions against heating honey strongly or drinking boiling liquids right after honey.",
        "modern_note": "High heat degrades honey's delicate aroma/enzymes and raises HMF levels slightly, though it is not acutely poisonous at normal food temperatures. Stir honey in only once drinks are lukewarm. Never give honey to infants under 12 months (botulism risk).",
        "severity": "heat_caution",
    },
    {
        "id": "honey_ghee_equal",
        "items": ["honey", "ghee"],
        "display": "Honey + Ghee (equal weight)",
        "type": "Proportion antagonism (Matra Viruddha)",
        "citation": "Su26#84, Su26#86",
        "traditional_note": "Classically flagged when mixed in equal weight proportions (distinct from unequal culinary amounts).",
        "modern_note": "Modern food science has not demonstrated acute toxicity from small culinary blends, though combining pure sugar + pure fat is very energy-dense.",
        "severity": "traditional_caution",
    },
    {
        "id": "curd_night",
        "items": ["curd", "yogurt", "dahi", "night", "dinner", "evening"],
        "display": "Plain Curd at Night",
        "type": "Time antagonism (Kala Viruddha)",
        "citation": "Su7#61-62",
        "traditional_note": "Traditionally discouraged heavy plain curd at night; if eaten, pair lightly (e.g., moong dal soup, mild spice, or diluted buttermilk earlier in the day).",
        "modern_note": "Plain yogurt is generally safe and probiotic for most adults; if you experience reflux or nasal congestion at night, diluted daytime buttermilk may feel lighter.",
        "severity": "traditional_caution",
    },
    {
        "id": "radish_milk",
        "items": ["radish", "mooli", "milk", "garlic", "tulsi"],
        "display": "Radish / Garlic / Tulsi + Milk",
        "type": "Combination antagonism",
        "citation": "Su26#84",
        "traditional_note": "Traditional texts suggest spacing sharp aromatics like radish, garlic, or tulsi apart from plain milk.",
        "modern_note": "Flavor-wise they clash for most palates; no acute toxicity is established clinically, though spacing pungent foods from milk can suit sensitive stomachs.",
        "severity": "traditional_caution",
    },
    {
        "id": "milk_legumes_heavy",
        "items": ["milk", "urad", "black gram", "rajma", "horse gram", "kulattha"],
        "display": "Milk + Heavy Pulses (Urad / Horse Gram)",
        "type": "Combination / heaviness caution",
        "citation": "Su26#84",
        "traditional_note": "Classically discouraged mixing plain milk directly with heavy legumes.",
        "modern_note": "Combining rich dairy and dense legumes in one heavy sitting may feel bloating for sensitive digesters; space them or season with gentle spices.",
        "severity": "traditional_caution",
    },
]

EIGHTEEN_ANTAGONISM_CATEGORIES: List[str] = [
    "Person / constitution (Desha/Satmya mismatch)",
    "Climate / place (e.g., very drying food in arid heat)",
    "Season / time (e.g., icy food in winter, fiery spice in peak summer)",
    "Digestive capacity (Agni mismatch)",
    "Proportion / dose (e.g., equal honey & ghee by weight)",
    "Habit suitability (abrupt unaccustomed changes)",
    "Dosha aggravation",
    "Processing / overheating",
    "Potency clash (hot vs cold Virya)",
    "Bowel sensitivity",
    "Current health state / exertion",
    "Meal order / eating before urges or appetite",
    "Temperature sequence",
    "Poor/incomplete/burnt cooking",
    "Incompatible ingredient pairing",
    "Unpalatable or disliked food",
    "Unripe, overripe, or spoiled quality",
    "Distracted or stressful eating environment",
]

ANUPANA_PRINCIPLES: List[dict] = [
    {"context": "Dry / light meals or chilly weather", "traditional_afterdrink": "Warm water or light cumin/ginger infusion", "citation": "Su27#319-325"},
    {"context": "Spicy / warm meals or hot summer days", "traditional_afterdrink": "Cool plain water, diluted buttermilk, or sweet lassi (daytime)", "citation": "Su27#319-325"},
    {"context": "Heavy / rich festive meals", "traditional_afterdrink": "Warm water sipped gently (avoid ice-cold beverages)", "citation": "Su27#319-325"},
    {"context": "Note on modern safety", "traditional_afterdrink": "Classical verses also listed fermented wines for specific conditions — excluded from wellness recommendations here.", "citation": "Safety filter"},
]

# --- SECTION 5 & 7: RASAYANA, MAHAKASHAYAS, YAVAGU & SUPERVISED THERAPIES ---

ACHARA_RASAYANA: List[dict] = [
    {"pillar": "Truthful & Calm Speech", "practice": "Speak honestly, kindly, and avoid harsh gossip or reactivity.", "citation": "Ci1.4#30-35"},
    {"pillar": "Emotional Steadiness", "practice": "Cultivate patience, humility, freedom from chronic anger, and steady self-control.", "citation": "Ci1.4#30-35"},
    {"pillar": "Balanced Sleep & Activity", "practice": "Protect regular waking/sleep rhythm without over-exertion or excess idleness.", "citation": "Ci1.4#30-35"},
    {"pillar": "Non-Violence & Compassion", "practice": "Extend kindness, generosity, and respectful care to family, elders, and community.", "citation": "Ci1.4#30-35"},
    {"pillar": "Cleanliness & Mindful Senses", "practice": "Keep living spaces clean and consume calming, wholesome media and surroundings.", "citation": "Ci1.4#30-35"},
    {"pillar": "Alcohol-Free Moderation", "practice": "Choose clear-headed habits over intoxicants; nourish with simple wholesome food.", "citation": "Ci1.4#30-35"},
]

MEDHYA_RASAYANAS: List[dict] = [
    {"name": "Mandukaparni (Gotu Kola / Centella asiatica)", "traditional_role": "Traditionally cited for supporting calm focus and memory.", "safety_note": "Culinary leaf/cultural overview only. Concentrated extracts may interact with liver-metabolized meds or cause drowsiness — consult a clinician."},
    {"name": "Yashtimadhu (Licorice root / Glycyrrhiza glabra)", "traditional_role": "Historically taken with milk in classical study texts.", "safety_note": "IMPORTANT: Excess licorice can raise blood pressure and lower potassium — avoid concentrated use with hypertension, kidney, or heart conditions."},
    {"name": "Guduchi / Giloy (Tinospora cordifolia)", "traditional_role": "Traditionally used in seasonal immunity and vitality lore.", "safety_note": "IMPORTANT: Case reports link unsupervised high-dose giloy supplements to liver stress and autoimmune flares — never self-medicate."},
    {"name": "Shankhapushpi (Convolvulus pluricaulis)", "traditional_role": "Singled out classically for mental tranquility and study focus (Ci1.3#31).", "safety_note": "Educational reference only; safety in pregnancy, children, or alongside sedatives/thyroid meds requires medical guidance."},
]

# All 50 Mahakashaya category index from Su4 (Groups I–X, 49 detailed + #36 missing note!)
MAHAKASHAYA_GROUPS: List[dict] = [
    {"group": "I", "theme": "Vitality & Digestive Balance", "citation": "Su4#9", "categories": ["Vitalizers", "Bulk-Promoters", "Lightening/Emaciating", "Mass-Breaking", "Union-Promoting", "Appetizers"]},
    {"group": "II", "theme": "Strength, Skin, Voice & Appetite", "citation": "Su4#10", "categories": ["Tonics", "Complexion-Promoting", "Voice/Throat-Supporting", "Cordials (Digestive Taste)"]},
    {"group": "III", "theme": "Internal Cleansing & Skin Care", "citation": "Su4#11", "categories": ["Anti-Saturatives (9 listed in source)", "Anti-Hemorrhoidals", "Skin-Supporting", "Anti-Pruritics", "Anthelmintics", "Anti-Poison (Historical)"]},
    {"group": "IV", "theme": "Nourishment & Reproductive Lore", "citation": "Su4#12", "categories": ["Lactation-Supporting", "Lactation-Purifying", "Vitality-Supporting (Shukra)", "Shukra-Purifying"]},
    {"group": "V", "theme": "Supervised Preparatory Categories", "citation": "Su4#13", "categories": ["Sub-Oleatives (9 listed in source)", "Sub-Diaphoretics", "Sub-Emetics (clinical only)", "Sub-Purgatives (clinical only)", "Sub-Niruha Enema (clinical only)", "Sub-Anuvasana Enema (clinical only)", "Sub-Errhines / Nasya (clinical only)"]},
    {"group": "VI", "theme": "Upper GI Comfort & Hydration", "citation": "Su4#14", "categories": ["Anti-Emetics", "Thirst-Soothing", "Anti-Hiccup"]},
    {"group": "VII", "theme": "Elimination & Urinary Balance", "citation": "Su4#15", "categories": ["Fecal Astringents", "Fecal Color-Normalizing", "Anti-Diuretics", "Urinary Color-Normalizing", "Diuretics"]},
    {"group": "VIII", "theme": "Respiratory & Comfort (Note: #36 omitted in detail)", "citation": "Su4#16", "categories": ["Breathing-Comfort", "Anti-Tussive (listed in p. 545 overview ONLY — missing from p. 548 detail)", "Anti-Inflammatory / Dashamula", "Temperature-Soothing", "Fatigue-Relieving (Acopics)"]},
    {"group": "IX", "theme": "Temperature, Comfort & GI Soothing", "citation": "Su4#17", "categories": ["Cooling / Refrigerants", "Warming / Califacients", "Anti-Allergics (Traditional)", "Body-Ache Soothing", "Intestinal Spasm-Soothing"]},
    {"group": "X", "theme": "Vitality & Longevity Lore", "citation": "Su4#18", "categories": ["Hemostatics (historical)", "Sensostatics (historical)", "Resuscitatives (historical)", "Prenatal Lore (historical only)", "Age-Sustaining / Vayasthapana"]},
]

# Culinary-safe kitchen inspirations from Su2#17-33 (Pancamula typo fixed!)
CULINARY_YAVAGU_GRUELS: List[dict] = [
    {"name": "Warm Ginger & Cumin Rice-Moong Broth", "inspiration": "Appetizing light gruel (Su2#18)", "note": "Simple home comfort soup with gentle culinary spices — great when you want a light dinner."},
    {"name": "Pomegranate & Coriander Cooling Rice Gruel", "inspiration": "Astringent–appetizing gruel (Su2#19)", "note": "Lightly tart rice porridge topped with fresh coriander and pomegranate arils."},
    {"name": "Barley, Amla & Mild Ghee Morning Gruel", "inspiration": "Throat-soothing barley preparation (Su2#31)", "note": "Warm whole-barley porridge lightly flavored with black pepper and gooseberry (amla)."},
    {"name": "Thin Spiced Buttermilk & Rice Water", "inspiration": "Light post-rich-meal palate reset (Su2#30)", "note": "Diluted churned curd (takra) with roasted cumin after heavier festive meals."},
    {"name": "Dry-Grape, Puffed Rice & Ginger Hydration Drink", "inspiration": "Thirst-soothing light drink (Su2#24)", "note": "Traditional hydrating infusion inspired by simple puffed-rice water (laja manda) with raisins."},
]

SUPERVISED_THERAPIES_OVERVIEW: List[dict] = [
    {"name": "Shad Upakrama (6 Core Actions)", "citation": "Su22#3-8", "summary": "Classical conceptual balance between Reducing (Langhana), Nourishing (Brmhana), Drying (Ruksana), Oiling (Snehana), Warming/Sweating (Swedana), and Checking (Stambhana).", "safety": "Conceptual framework only — never attempt aggressive fasting or sweating protocols when unwell."},
    {"name": "Panchakarma (5 Supervised Procedures)", "citation": "Su7#46-50, Vi8#126-127", "summary": "Vamana (emesis), Virechana (purgation), Basti (medicated enema), Nasya (nasal therapy), and Raktamokshana (historical bloodletting). Classically timed around seasonal transitions.", "safety": "STRICTLY supervised clinical procedures performed only by qualified, licensed physicians. Do NOT attempt at home."},
]

TEN_ADMIN_TIMES: List[dict] = [
    {"code": 1, "timing": "Before meal (day / night)", "citation": "Ci30#298-300"},
    {"code": 2, "timing": "During mid-meal (day / night)", "citation": "Ci30#298-300"},
    {"code": 3, "timing": "After meals (day / night)", "citation": "Ci30#298-300"},
    {"code": 4, "timing": "Frequently / small repeated sips", "citation": "Ci30#298-300"},
    {"code": 5, "timing": "Before and after meals", "citation": "Ci30#298-300"},
    {"code": 6, "timing": "Mixed with meal / between morsels", "citation": "Ci30#298-300"},
]


def check_food_pairing(item_a: str, item_b: str) -> dict:
    """Educational checker comparing two everyday items against Charaka's Viruddha Ahara notes."""
    a = item_a.strip().lower()
    b = item_b.strip().lower()
    combined_tokens = f"{a} {b}"

    matches: List[dict] = []
    for rule in VIRUDDHA_AHARA_PAIRS:
        hit_a = any(k in a for k in rule["items"])
        hit_b = any(k in b for k in rule["items"])
        if hit_a and hit_b:
            # Make sure two *distinct* concepts triggered (e.g. avoid "milk + milk")
            matched_a = next(k for k in rule["items"] if k in a)
            matched_b = next(k for k in rule["items"] if k in b)
            if matched_a != matched_b:
                # Special check for honey + heat/hot keywords
                if rule["id"] == "honey_heated":
                    has_honey = "honey" in combined_tokens
                    has_heat = any(h in combined_tokens for h in ("hot", "boiling", "baked", "cooked", "tea", "warm water"))
                    if not (has_honey and has_heat):
                        continue
                if rule["id"] == "curd_night":
                    has_curd = any(c in combined_tokens for c in ("curd", "yogurt", "dahi"))
                    has_night = any(t in combined_tokens for t in ("night", "dinner", "evening"))
                    if not (has_curd and has_night):
                        continue
                if rule["id"] == "milk_fish":
                    if not ("milk" in combined_tokens and "fish" in combined_tokens):
                        continue
                if rule["id"] in ("milk_sour_fruit", "radish_milk", "milk_legumes_heavy"):
                    has_milk_a = "milk" in a
                    has_milk_b = "milk" in b
                    if not (has_milk_a ^ has_milk_b):
                        continue
                if rule["id"] == "honey_ghee_equal":
                    if not ("honey" in combined_tokens and "ghee" in combined_tokens):
                        continue
                matches.append(rule)

    if matches:
        return {
            "item_a": item_a.strip(),
            "item_b": item_b.strip(),
            "flagged": True,
            "matches": matches,
            "disclaimer": (
                "Traditional Ayurvedic caution from Charaka Samhita (Su26 / Su7). "
                "Modern evidence notes are included honestly — consult a doctor or dietitian for allergies, "
                "intolerances, or medical diets."
            ),
        }

    return {
        "item_a": item_a.strip(),
        "item_b": item_b.strip(),
        "flagged": False,
        "matches": [],
        "message": (
            f"No commonly cited Viruddha Ahara caution matched '{item_a.strip()}' + '{item_b.strip()}'. "
            "Still follow general comfort principles: fresh preparation, moderate portions, and watching for personal food allergies."
        ),
        "disclaimer": HEALTH_DISCLAIMER,
    }

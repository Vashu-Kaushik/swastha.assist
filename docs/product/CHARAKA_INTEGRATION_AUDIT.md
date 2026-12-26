# Dataset & Source Audit — *Charaka Samhita* (Volume I PDF & Companion JSON)

**Sources audited:**
- PDF: `Charaka-Samhita-Acharya-Charaka.pdf` (621 pp., *Charaka Samhita · Handbook on Ayurveda*, Volume I, ed. Gabriel Van Loon, 2002/2003; English translation credited to P. V. Sharma)
- JSON: `c:\Users\vashu\Downloads\Charaka-Volume-I.json` (`schema_version: "1.0"`, 6,081,174 bytes, 4,949 passages, 200 tables, 340 food-chart rows, 49 extractive lists across 50 overview categories, 21 measure lines, 2,656 reference occurrences, 48 review-queue entries)

---

## 1. Scope & Licensing Boundary

- **Volume II absent:** Volume II (*Specific Diseases*, referenced on p. 5 as starting p. 629) is not present in either uploaded file and is excluded from scope.
- **Copyright respected:** Both PDF p. 2 and JSON `source.use` restrict redistribution of the edited handbook without permission. **No verbatim copyrighted passages** are copied into Swastha Assist; all integrated material is freshly paraphrased, structured educational copy attributed to classical sutra citations (`Su`, `Ni`, `Vi`, `Sa`, `In`, `Ci`, `Ka`, `Si`).
- **Medical safety notice:** Strictly honors `source.health_notice` — historical/cultural study only, never medical advice, diagnosis, prescribing, or automated dosing.

---

## 2. Source Errata Caught & Corrected

| Location | Issue Found in PDF / JSON | How Swastha Assist Handles It |
|---|---|---|
| p. 10 Sutra Key | Lists `Nidanasthana` as `18` chapters (total 130) | Corrected to `8` chapters (total **120**) matching pp. 103–106 |
| p. 20 Twenty Gunas Table | Sanskrit column shifted vertically vs English column (e.g., `hot-cold` paired with `Guru-laghu`) | Re-aligned all 10 Sanskrit–English opposite pairs accurately in `charaka_data.py` |
| p. 26 Sweet Taste Elements | Lists water only for *Madhura* | Corrected to **Earth + Water** (*Prithvi* + *Ap*) |
| pp. 545–548 Mahakashayas | Overview lists 50 categories; Group VIII detail omits *anti-tussive* (#36); two lists have 9 herbs | Shown honestly (10 groups overview with missing #36 flagged transparently) |
| p. 614 Gruel Row | Labels *Laghu Pancamula* herbs as `[Brhat/ ...] Pancamula` | Aligned with the p. 615 correction (Laghu = 5 smaller roots) |
| pp. 388, 447, 455, 474, 565, 601 | Unit/OCR typos (`800 liters`, `240Kg. 480mg.`, `0 gm`, `Ai12`, `pasrta`, `1.3` quarter mislabel) | Excluded all raw quantitative clinical recipes/doses |

---

## 3. Content Intentionally Excluded for Safety & Ethics

1. **Toxic minerals, metals & vesicants:** realgar, orpiment, copper sulfate, mercurial collyrium, metal *bhasmas* (gold/silver/copper/iron), and *bhallataka*.
2. **Potent evacuatives & DIY cleansing:** *Kalpasthana* 600 emetic/purgative preparations, DIY enemas (*Basti*), and *Raktamokshana* (bloodletting).
3. **Fatal-sign predictions:** *Indriyasthana* omens, dreams, and impending-death predictions.
4. **Sex selection & dated social bias:** *pumsavana* sex-selection rituals and archaic caste/gender statements.
5. **Alcohol & raw animal-derived prescriptions:** wines/fermented liquors, raw animal blood, bile, testicles, urine, and feces.
6. **Diagnostic/dosing claims:** no dosha/personality label boxes, no disease-cure claims, no automated herb dosing.

---

## 4. Where Safe Paraphrased Concepts Are Integrated in Swastha Assist

| Classical Domain (Citations) | App Location | Integration Type |
|---|---|---|
| 6 Seasons / *Ritucharya* (`Su6`, `Su17#114`) | `/dashboard/charaka?tab=seasons`, `/dashboard/healthy-kitchen` | Auto-detects active Indian season + plant-forward lifestyle guidance |
| 3 Doshas, corrected 20 Gunas, 6 Rasas, 4 Agnis, 5 Mahabhutas, 7 Dhatus, 3 Life Stages (`Su1`, `Su26`, `Vi1`, `Vi6`, `Vi8`) | `/dashboard/charaka?tab=principles` | Structured reference tables & explanations |
| 9 Rules of Eating, 8 Diet Variables, 1/3 Stomach Rule, Agrya, Anupana, safe Food Taxonomy (`Vi1#21-24`, `Vi2#3`, `Su25`, `Su27`) | `/dashboard/charaka?tab=food`, `/dashboard/nutrition` | Visual balance bar, filterable safe food table & cross-link |
| *Viruddha Ahara* incompatible pairings & 18 antagonism contexts (`Su26`, `Su7#61-62`) | `/dashboard/charaka?tab=food` (`GET /api/v1/charaka/check-food-pairing`) | Interactive checker contrasting traditional caution vs modern nutrition evidence |
| *Dinacharya*, Moderate Exercise (`Su7#31-35`), 13 Natural Urges (`Su7#5-24`) | `/dashboard/charaka?tab=daily` | Modernized safe daily-living reference (no smoking/mercury/DIY enemas) |
| Quarter-Step Habit Change (`Su7#36-37`) | `/dashboard/charaka?tab=daily`, `/dashboard/routine` | Interactive 25% → 50% → 75% → 100% habit-adoption tracker + Routine banner |
| 3 Mental Qualities (*Sattva/Rajas/Tamas*, `Sa4#36-40`) | `/dashboard/know-yourself`, `/dashboard/charaka?tab=daily` | Non-labeling reflective check-in prompts |
| *Achara Rasayana* (`Ci1.4#30-35`), 4 *Medhya Rasayanas* (`Ci1.3#30-31`) | `/dashboard/charaka?tab=rasayana`, `/dashboard/mental-wellness` | Behavioral conduct habits + strict clinical interaction warnings (BP/liver) |
| 50 *Mahakashaya* groups (`Su4`), culinary *Yavagu* (`Su2`), *Shad Upakrama* (`Su22`), *Panchakarma* (`Su7#46-50`) | `/dashboard/charaka?tab=rasayana` | Educational overview with explicit supervised-clinical-only safety notices |
| 8 Paraphrased Articles + RAG Corpus | `/library`, `/dashboard/library`, `/dashboard/assistant` | Idempotently seeded into `articles` & `knowledge_documents` for cited Swastha AI retrieval |

---

## 5. Verification Checklist

- Backend API endpoints verified via `apps/api/tests/test_api_flows.py` (`GET /api/v1/charaka/*`, pairing checker false-positive guards, idempotent seed articles, and RAG retrieval in Swastha AI).
- Frontend verified with `npm.cmd run typecheck` and `npm.cmd run build` in `apps/web`.
- All content retains `review_status: "awaiting_clinical_review"` until formally reviewed by licensed clinicians/nutritionists.

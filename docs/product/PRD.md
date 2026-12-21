# Swastha Assist — Product Requirements Document (PRD)

**Product Name:** Swastha Assist  
**Tagline:** Ancient wisdom. Modern wellness.  
**Brand Statement:** A healthier life, thoughtfully personalized.  
**Category:** Personalized preventive healthcare and holistic wellness management platform  
**Primary Market:** India (architected for international expansion)  
**Version:** 1.0 (Full-Stack Rebuild of Original 2024 Academic Concept)

---

## 1. Vision & Philosophy

Swastha Assist bridges modern evidence-based preventive wellness practices with India's traditional knowledge of yoga, meditation, Ayurveda-inspired lifestyle habits (*Dinacharya*, *Ritucharya*), and balanced living. Traditional practices are presented respectfully as cultural and complementary wellness tools — never as medical cures or replacements for qualified healthcare professionals.

## 2. Target Audiences

1. Adolescents and teenagers (age-gated with guardian consent controls before sensitive health fields)
2. University students
3. Working professionals (including remote and night-shift workers)
4. Adults and homemakers
5. Senior citizens (with senior-friendly typography and simplified navigation mode)
6. Caregivers and family members
7. Content editors, moderators, administrators, and future verified healthcare professionals

## 3. Core Pillars & Modules

1. **Routine Planner & Analyzer** — Profession/age-aware templates, daily timeline, weekly calendar, CRUD, completion, overlap detection, balance analyzer, personality development goals, `.ics` calendar export.
2. **Personalized Nutrition & Healthy Kitchen** — Adult BMI calculator (kg/m² with explicit limitations; never applied to minors), documented Mifflin-St Jeor energy estimates (adults only, non-restrictive), Indian food composition catalog, daily/weekly meal planner with swapping, grocery list generator, Healthy Kitchen education, Satvik/Rajsik/Tamsik cultural guide, Ayurvedic herbs & spices library with contraindications.
3. **Physical Fitness & Yoga Academy** — Beginner/Intermediate/Advanced workouts, rest timers, exercise alternatives, safety notes, structured multi-day yoga courses with Sanskrit names, contraindications, and progression tracking.
4. **Mental Wellness** — Daily mood/energy/stress/sleep check-ins, guided text meditations, interactive breathing timers, optional traditional practices (mantras, mudras, pranayama), wellness screening questionnaires with disclaimers, and crisis escalation featuring verified Indian helplines (Tele-MANAS `14416`, Emergency `112`, KIRAN `1800-599-0019`).
5. **Know Yourself (Intrapersonal Development)** — Guided reflection workspace across 11 categories, goals & milestones, weekly/monthly reflections, timeline, export, zero pseudoscientific personality labels.
6. **Health Worksheets & Assessments** — Versioned questionnaire engine preserving the original **Healthy Sleep Form** and **Sanitation and Hygiene Form** with varied input types, save/resume, transparent scoring, history, and comparisons.
7. **Digital Health Card** — Personal health profile, vitals/measurements with units/timestamps/sources, private document vault with signed expiring download URLs, chronological timeline, granular revocable sharing with audit logs, printable summary export. No public QR codes.
8. **Health Journal & Knowledge Library** — Dual experience: public educational library covering all original categories (grounded in credible WHO/ICMR/NIN/peer-reviewed references, honestly labeled with review status) and private personal health journal.
9. **Advice Corner** — Separate guidance spaces for Adolescents, Adults, and Senior Citizens.
10. **Swastha AI & RAG Engine** — Provider-independent (Google Gemini / Amazon Bedrock / deterministic rule-based fallback), knowledge retrieval with citations, safety screening & emergency escalation, user-confirmed action proposals, honest unconfigured states.
11. **Health Analytics, Habits & Notifications** — Recharts trend visualizations grounded in actual user records, missing-data handling, transparent calculations, non-punitive habit tracking, IST timezone, quiet hours, in-app notifications.
12. **Extended Ecosystem** — Family & caregiver permissions, moderated community forum (health records isolated from public profiles), honest healthcare professional directory architecture (no invented doctors), least-privilege Administration Portal, English & Hindi localization.

## 4. Non-Negotiable Quality Standards

- Zero non-functional buttons, empty routes, fake APIs, or fabricated health metrics.
- Zero invented doctors, testimonials, ratings, user counts, certifications, or regulatory compliance claims.
- Zero synthetic health values presented as real user data; demonstration accounts are explicitly labeled.
- Core workflows function completely without paid AI or external API credentials.
- Strict separation between medical advice (prohibited) and educational wellness guidance.

# Swastha Assist — Seed Data Notes

All seeded development data in `apps/api/app/seed.py` is **explicitly labeled synthetic data** for demonstration and testing purposes only.

- **Demo user account (non-clinical synthetic profile):** `demo@swastha-assist.local` / `SwasthaDemo!2026`
- **Admin demo account (least-privilege platform admin):** `admin@swastha-assist.local` / `SwasthaAdmin!2026`
- **Indian food composition items:** Seeded with common everyday Indian foods citing reference composition sources (ICMR-NIN Indian Food Composition Tables 2017 / USDA FoodData Central approximations clearly marked as `source_status`).
- **Editorial Health Library articles:** Grounded in public WHO / ICMR / NIN / MoHFW guidance concepts and transparently marked with `review_status: "awaiting_clinical_review"` until signed off by licensed healthcare professionals.
- **No invented doctors:** The professional directory starts with an honest empty state (or clearly flagged demonstration notice) and keeps telemedicine, video consultations, and payments disabled.

# Swastha Assist

**Ancient wisdom. Modern wellness.**  
*A healthier life, thoughtfully personalized.*

Swastha Assist is a full-stack preventive healthcare and holistic wellness web application built with **Next.js (App Router, TypeScript strict, Tailwind CSS)** and **FastAPI (Python 3.13, SQLAlchemy 2.0, Pydantic v2, Alembic)**. It preserves and modernizes every meaningful concept from the original *Swastha Assist* project documents (`SWASTHA ASSIST 4.pdf` and `PBL REPORT (3).pdf`).

> **Important Medical & Regulatory Disclaimer:** Swastha Assist provides educational wellness tools only and does **not** diagnose medical conditions, prescribe medication, or replace qualified healthcare professionals. Traditional Indian wellness practices are presented respectfully as cultural and complementary lifestyle education. Demonstration accounts contain explicitly labeled synthetic records.

---

## Core Modules

1. **Routine Planner & Analyzer** (`/dashboard/routine`) — 8 profession/age templates (school student, university student, office professional, remote worker, night shift, homemaker, senior citizen, weekend), custom activity CRUD, duration calculator, overlap detection, balance recommendations, and `.ics` calendar export.
2. **Personalized Nutrition** (`/dashboard/nutrition`) — Adult BMI (kg/m² with explicit limitations; strictly blocked for minors under 18), Mifflin-St Jeor maintenance energy estimates, weekly Indian meal planner with meal swapping, grocery list generator, and Indian Food Composition catalog.
3. **Healthy Kitchen & Traditional Wisdom** (`/dashboard/healthy-kitchen`) — Kitchen hygiene, storage, seasonal eating, herbs/spices with interaction warnings, and a respectful cultural explanation of **Satvik, Rajsik, and Tamsik** clearly distinguished from clinical nutrition.
4. **Physical Fitness & Yoga Academy** (`/dashboard/fitness`) — Beginner/Intermediate/Advanced workouts with live rest timer and completion history, plus structured multi-day Yoga Academy courses with Sanskrit names, safety precautions, and contraindications.
5. **Mental Wellness** (`/dashboard/mental-wellness`) — Private daily mood/energy/stress check-ins, interactive 4–4–4–4 breathing pacer, honest guided text meditations, optional traditional practices (pranayama, mudras, mantras), and crisis escalation featuring verified Indian helplines (Emergency `112`, Tele-MANAS `14416`, KIRAN `1800-599-0019`).
6. **Know Yourself** (`/dashboard/know-yourself`) — Intrapersonal reflection workspace across 11 categories, weekly/monthly cadence, personal goals & milestones, and JSON export.
7. **Health Assessments** (`/dashboard/assessments`) — Versioned questionnaire engine upgrading the original **Healthy Sleep Form** and **Sanitation & Hygiene Form** with save/resume drafts, transparent scoring, and history.
8. **Digital Health Card** (`/dashboard/health-card`) — Private profile, allergies, conditions, medications, user-entered measurements, secure document vault (PDF/PNG/JPG/WEBP ≤ 10 MB with magic-byte checks and expiring signed URLs), revocable time-limited doctor sharing (no public QR codes), and printable summary.
9. **Health Library & Personal Journal** (`/library`, `/dashboard/library`, `/dashboard/journal`) — Dual experience: source-cited editorial articles (honestly marked *Awaiting Clinical Review*) and a separate private daily health journal.
10. **Advice Corner** (`/dashboard/advice-corner`) — Dedicated guidance for Adolescents, Adults, and Senior Citizens.
11. **Swastha AI** (`/dashboard/assistant`) — Provider-independent AI service (Gemini API / Amazon Bedrock slot / honest deterministic rule-based fallback), RAG retrieval with citations, safety guardrails, and user-confirmed action proposals.
12. **Health Insights** (`/dashboard/insights`) — Recharts visualizations driven solely by logged user data, missing-day honesty, and CSV export.
13. **Community, Family, Settings & Admin Portal** (`/dashboard/community`, `/dashboard/settings`, `/dashboard/admin`) — Moderated discussions (isolated from private health records), honest professional directory (no invented doctors), family invites & revoke, English/Hindi (`en`/`hi`) + Senior-Friendly `A+` mode, JSON data export, account deletion, and least-privilege RBAC admin portal.

---

## Local Quick Start (Zero External Credentials Required)

### 1. Start the Backend API (FastAPI)

```powershell
cd apps/api
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- Automatically initializes the local SQLite database (`apps/api/data/swastha_local.db`) and idempotently seeds reference catalogs and clearly labeled demo accounts.
- Interactive OpenAPI docs: `http://127.0.0.1:8000/docs`

### 2. Start the Frontend (Next.js)

```powershell
cd apps/web
npm.cmd run dev
```

- Open `http://localhost:3000`

### 3. Demonstration Accounts (Synthetic Data Only)

| Role | Email | Password |
|---|---|---|
| Demo User | `demo@swastha-assist.local` | `SwasthaDemo!2026` |
| Demo Admin (Least-Privilege) | `admin@swastha-assist.local` | `SwasthaAdmin!2026` |

Or register a fresh account at `/auth/register` to start with a clean empty workspace and 6-step onboarding.

---

## Running with Docker Compose (PostgreSQL + pgvector)

```bash
docker compose up --build
```

---

## Running Automated Tests

### Backend (Pytest)
```powershell
cd apps/api
.\.venv\Scripts\python.exe -m pytest -v
```

### Frontend Typecheck & Production Build
```powershell
cd apps/web
npm.cmd run typecheck
npm.cmd run build
```

---

## Documentation Index

- [PRD](docs/product/PRD.md)
- [Feature Traceability Matrix](docs/product/FEATURE_TRACEABILITY.md)
- [System Architecture](docs/architecture/ARCHITECTURE.md)
- [Database ER Diagram](docs/architecture/DATABASE_ER.md)
- [Security & Privacy Guide](docs/security/SECURITY_PRIVACY.md)
- [Deployment Guide](infrastructure/deployment/DEPLOYMENT_GUIDE.md)
- [Environment Template](.env.example)

---

## Known Limitations & Pre-Production Checklist

- **Upgrade Next.js:** `npm install` flagged `next@15.5.4` (CVE-2025-66478); bump to the latest patched 15.x release prior to public deployment.
- **External Integrations (Unconfigured by Default):** Live LLM responses (`GEMINI_API_KEY` / Bedrock runtime), Supabase Auth & Storage, Google OAuth, and SMTP email delivery are wired via `.env` and gracefully disclose local fallbacks when unconfigured.
- **Clinical & Regulatory Sign-Off:** Health Library content, food composition values, and assessment wording require formal review by licensed clinicians/dietitians. No ABDM/ABHA integration, telemedicine consultation, or clinical payment flow is enabled.

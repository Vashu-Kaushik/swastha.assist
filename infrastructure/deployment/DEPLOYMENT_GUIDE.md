# Swastha Assist — Deployment Guide

## 1. Frontend (Vercel)
1. Import repository in Vercel with Root Directory `apps/web`.
2. Set `NEXT_PUBLIC_API_URL=https://<your-api-domain>/api/v1`.
3. Note: Upgrade `next` to the latest patched 15.x release before production launch (see CVE-2025-66478 notice reported during initial install).

## 2. Backend API (AWS ECS / App Runner / Fly.io / Render)
1. Build from `infrastructure/docker/api.Dockerfile` with context `apps/api`.
2. Configure environment variables from `.env.example`:
   - `APP_ENV=production`
   - `DATABASE_URL=postgresql+psycopg://...` (Supabase PostgreSQL connection string)
   - `JWT_SECRET_KEY` and `DOCUMENT_SIGNING_KEY` (strong 48+ byte random secrets)
   - `COOKIE_SECURE=true`
   - `CORS_ORIGINS=https://<your-vercel-domain>`
   - Optional: `GEMINI_API_KEY` (or AWS credentials for Bedrock)

## 3. Database & Storage (Supabase / PostgreSQL)
1. Start the API once or run Alembic migrations to create all tables.
2. Execute `database/migrations/001_supabase_rls_and_pgvector.sql` to enable `pgvector` and Row Level Security policies on all private user-owned tables.
3. Create a private Supabase Storage bucket named `medical-documents-private` (`public = false`).

## 4. Remaining External Integration Requirements
- **Live AI (Optional):** Set `GEMINI_API_KEY` (or wire `boto3` + IAM for Amazon Bedrock). Core features work completely with the deterministic rule-based fallback.
- **Email Verification / Reset:** Configure `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`.
- **Google OAuth:** Configure `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` via Supabase Auth.
- **Clinical Content Review:** All Health Library articles and nutrition figures require formal review by licensed clinicians/dietitians before production patient launch.
- **ABDM / ABHA & Telemedicine:** Intentionally disabled until authorized regulatory approval and verified provider onboarding are complete.

# Swastha Assist — Security, Privacy & Responsible Healthcare Guide

## 1. Security Controls Implemented

- **Authentication**: bcrypt password hashing (cost 12), HMAC-SHA256 JWT sessions stored in `HttpOnly; SameSite=Lax` cookies (plus Bearer support for REST API clients), email verification tokens, password reset tokens, account deletion, and full JSON data export.
- **Authorization**:
  - Server-side ownership checks on every private resource (`user_id == current_user.id`).
  - Least-privilege RBAC (`user`, `caregiver`, `professional`, `content_editor`, `moderator`, `admin`).
  - Administrators are explicitly **denied** unrestricted read access to private health cards, medical documents, mental wellness logs, and personal reflections.
  - Row Level Security policies provided in `database/migrations/001_supabase_rls_and_pgvector.sql` for Supabase/PostgreSQL deployments.
- **Private Document Vault**:
  - Allowlisted file types (`.pdf`, `.png`, `.jpg`, `.jpeg`, `.webp`), extension + magic-byte validation, max size 10 MB.
  - Randomized UUID storage keys outside any public static folder.
  - Short-lived HMAC-signed expiring download URLs (default 10 minutes).
  - Full audit trail for uploads, downloads, deletions, and sharing changes.
- **Health Record Sharing**:
  - Explicit user consent, granular record selection, time-limited tokens, immediate revocation, and access audit logs.
  - **No publicly accessible QR codes or unauthenticated record URLs.**
- **API Hardening**:
  - Strict Pydantic v2 input validation.
  - SQLAlchemy parameterized queries (SQL injection protection).
  - In-memory sliding-window rate limiting on auth & AI endpoints (configurable Redis-backed adapter for multi-replica production).
  - Security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, CSP-ready).
  - Safe CORS allowlist configured by environment variable.
- **AI Safety Guardrails**:
  - Pre-generation safety classifier screening for self-harm, severe distress, and acute emergency symptoms.
  - Verified Indian crisis resources displayed immediately: Emergency `112`, Tele-MANAS `14416` / `1-800-891-4416` (Govt. of India), KIRAN `1800-599-0019`.
  - Refusal of diagnosis, medication prescription/dosage changes, restrictive diets for minors, and unverified herbal cure claims.
  - Proposed database actions strictly require explicit user confirmation.
- **Privacy & Client Storage**:
  - Zero API keys or service-role secrets in client code.
  - Zero sensitive health records persisted in `localStorage` or logged to application logs.

## 2. Regulatory & Launch Disclaimer

Implementing technical security controls does **not** constitute legal, medical, or regulatory certification. Prior to collecting real patient health data in production, Swastha Assist requires:
1. Legal review under India's **Digital Personal Data Protection (DPDP) Act, 2023** and applicable health-data rules.
2. **ABDM / ABHA** authorization and sandbox certification before claiming any ABHA/ABDM integration.
3. Qualified medical, nutrition, yoga, and mental-health professional review of educational content and assessment scoring.
4. External penetration testing, encrypted cloud backups, key rotation, and TLS termination.
5. Verified clinician credentialing before enabling telemedicine, prescriptions, or clinical payments.

## 3. Backup & Recovery

- **PostgreSQL / Supabase**: Enable daily automated snapshots + Point-in-Time Recovery (PITR); test restore quarterly into an isolated staging database.
- **Private Storage**: Enable bucket versioning and cross-region encrypted replication.
- **Secrets**: Rotate `JWT_SECRET_KEY`, `DOCUMENT_SIGNING_KEY`, and AI provider keys via AWS Secrets Manager / Vercel / Supabase Vault.

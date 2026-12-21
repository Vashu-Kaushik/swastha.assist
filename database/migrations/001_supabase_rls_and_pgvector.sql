-- ============================================================================
-- Swastha Assist — Supabase / PostgreSQL Production Hardening Migration
-- Enables pgvector for semantic RAG retrieval and Row Level Security (RLS)
-- on all sensitive user-owned tables.
--
-- Apply this migration on PostgreSQL / Supabase after running Alembic head.
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS vector;

-- Vector embedding column upgrade for PostgreSQL + pgvector
ALTER TABLE IF EXISTS knowledge_embeddings
    ADD COLUMN IF NOT EXISTS embedding_vec vector(768);

CREATE INDEX IF NOT EXISTS idx_knowledge_embeddings_hnsw
    ON knowledge_embeddings
    USING hnsw (embedding_vec vector_cosine_ops)
    WHERE embedding_vec IS NOT NULL;

-- Helper function to read authenticated user ID from Supabase Auth JWT
CREATE OR REPLACE FUNCTION current_app_user_id() RETURNS text AS $$
    SELECT COALESCE(
        auth.uid()::text,
        current_setting('request.jwt.claim.sub', true)
    );
$$ LANGUAGE sql STABLE;

-- Enable Row Level Security on all private user-owned tables
DO $$
DECLARE
    tbl text;
    private_tables text[] := ARRAY[
        'user_profiles',
        'user_preferences',
        'consent_records',
        'family_profiles',
        'wellness_goals',
        'habits',
        'habit_logs',
        'routines',
        'routine_activities',
        'routine_completion_logs',
        'meal_plans',
        'grocery_lists',
        'workout_logs',
        'lesson_progress',
        'mood_logs',
        'meditation_sessions',
        'reflection_entries',
        'assessment_responses',
        'assessment_results',
        'sleep_logs',
        'hydration_logs',
        'health_profiles',
        'health_measurements',
        'medical_documents',
        'medications',
        'allergies',
        'medical_conditions',
        'health_journal_entries',
        'bookmarks',
        'chat_conversations',
        'notifications',
        'reminder_preferences',
        'record_sharing_permissions'
    ];
BEGIN
    FOREACH tbl IN ARRAY private_tables LOOP
        IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = tbl AND table_schema = 'public') THEN
            EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', tbl);
            EXECUTE format('DROP POLICY IF EXISTS %I_owner_policy ON %I', tbl, tbl);
            EXECUTE format(
                'CREATE POLICY %I_owner_policy ON %I FOR ALL USING (user_id = current_app_user_id()) WITH CHECK (user_id = current_app_user_id())',
                tbl, tbl
            );
        END IF;
    END LOOP;
END $$;

-- Strictly deny anonymous access to private tables
-- Administrators do NOT get unrestricted SELECT on health records via RLS.
-- Caregiver & professional access is enforced through explicit, revocable
-- record_sharing_permissions and caregiver_permissions checks in FastAPI.

-- Public read access for published editorial content
ALTER TABLE IF EXISTS articles ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS articles_public_read ON articles;
CREATE POLICY articles_public_read ON articles
    FOR SELECT USING (is_published = true);

-- Note: Create private Supabase Storage bucket manually or via Terraform:
-- Bucket name: medical-documents-private (public = false, max file size = 10MB)

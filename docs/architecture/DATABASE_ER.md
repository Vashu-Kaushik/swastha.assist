# Swastha Assist — Database ER Diagram

```mermaid
erDiagram
    users ||--o| user_profiles : has
    users ||--o| user_preferences : configures
    users ||--o{ consent_records : grants
    users ||--o{ family_profiles : owns
    users ||--o{ caregiver_permissions : grants_or_receives
    users ||--o{ wellness_goals : sets
    users ||--o{ habits : tracks
    habits ||--o{ habit_logs : logs
    users ||--o{ routines : plans
    routines ||--o{ routine_activities : contains
    routine_activities ||--o{ routine_completion_logs : records
    users ||--o{ meal_plans : creates
    meal_plans ||--o{ meal_plan_items : includes
    recipes ||--o{ recipe_ingredients : uses
    food_items ||--o{ food_nutrients : provides
    users ||--o{ grocery_lists : generates
    grocery_lists ||--o{ grocery_list_items : contains
    workout_programs ||--o{ workout_sessions : schedules
    workout_sessions ||--o{ exercises : includes
    users ||--o{ workout_logs : records
    yoga_courses ||--o{ yoga_lessons : contains
    users ||--o{ lesson_progress : tracks
    users ||--o{ mood_logs : logs
    users ||--o{ meditation_sessions : completes
    users ||--o{ reflection_entries : writes
    questionnaires ||--o{ questionnaire_versions : versions
    questionnaire_versions ||--o{ questionnaire_questions : defines
    users ||--o{ assessment_responses : submits
    assessment_responses ||--o| assessment_results : scores
    users ||--o{ sleep_logs : records
    users ||--o{ hydration_logs : records
    users ||--o| health_profiles : owns
    users ||--o{ health_measurements : tracks
    users ||--o{ medical_documents : uploads
    users ||--o{ medications : lists
    users ||--o{ allergies : lists
    users ||--o{ medical_conditions : lists
    users ||--o{ health_journal_entries : writes
    articles ||--o{ article_sources : cites
    users ||--o{ bookmarks : saves
    users ||--o{ chat_conversations : starts
    chat_conversations ||--o{ chat_messages : contains
    knowledge_documents ||--o{ knowledge_embeddings : embeds
    users ||--o{ notifications : receives
    users ||--o| reminder_preferences : configures
    users ||--o{ community_posts : authors
    community_posts ||--o{ community_comments : receives
    community_posts ||--o{ community_reports : flagged
    users ||--o| professional_profiles : applies
    users ||--o{ appointments : books
    users ||--o{ record_sharing_permissions : grants
    users ||--o{ audit_logs : generates
```

## Notes
- Every private user-owned table includes `user_id` indexed with cascade-on-delete for GDPR/DPDP-aligned account deletion.
- `database/migrations/001_supabase_rls_and_pgvector.sql` supplies production PostgreSQL Row Level Security policies and `pgvector` HNSW indexes for `knowledge_embeddings`.
- Administrators do not automatically receive access to private health records (`health_profiles`, `medical_documents`, `health_measurements`, `health_journal_entries`, `mood_logs`, `reflection_entries`).

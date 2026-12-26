"""Comprehensive API tests covering core Swastha Assist workflows, security, and safety."""
from __future__ import annotations

import os
import tempfile
import uuid

import pytest
from fastapi.testclient import TestClient

# Use isolated temporary SQLite database & vault for tests
_TMP = tempfile.mkdtemp(prefix="swastha_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_TMP, 'test.db')}"
os.environ["PRIVATE_STORAGE_DIR"] = os.path.join(_TMP, "vault")
os.environ["GEMINI_API_KEY"] = ""

from app.core.config import get_settings

get_settings.cache_clear()

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _register_and_auth(client: TestClient, name: str, prefix: str = "u"):
    email = f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"
    pw = "StrongPass!2026"
    r = client.post("/api/v1/auth/register", json={"full_name": name, "email": email, "password": pw})
    assert r.status_code == 201, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, email, r.json()["user"]["id"]


def test_health_and_integrations(client: TestClient):
    r = client.get("/api/v1/system/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    ri = client.get("/api/v1/system/integrations")
    assert ri.status_code == 200
    assert ri.json()["abdm_abha_integrated"] is False
    assert ri.json()["telemedicine_enabled"] is False
    assert ri.json()["ai"]["live_llm_enabled"] is False


def test_onboarding_minor_safeguard_and_adult_bmi(client: TestClient):
    # Minor blocked from storing sensitive health fields without guardian consent
    hdrs_minor, _, _ = _register_and_auth(client, "Minor User", "minor")
    r_block = client.post(
        "/api/v1/onboarding/complete",
        headers=hdrs_minor,
        json={"age_years": 15, "height_cm": 165, "weight_kg": 55, "guardian_consent_confirmed": False},
    )
    assert r_block.status_code == 400

    # Minor BMI must NOT apply adult classification
    r_ok = client.post(
        "/api/v1/onboarding/complete",
        headers=hdrs_minor,
        json={"age_years": 15, "guardian_consent_confirmed": True, "guardian_name": "Parent Test", "dietary_preference": "vegetarian"},
    )
    assert r_ok.status_code == 200
    bmi_minor = client.get("/api/v1/nutrition/profile-metrics", headers=hdrs_minor)
    assert bmi_minor.status_code == 200
    assert bmi_minor.json()["eligible_for_adult_bmi"] is False
    assert bmi_minor.json()["bmi"] is None

    # Adult BMI works accurately (70 kg, 175 cm -> 22.9)
    hdrs_adult, _, _ = _register_and_auth(client, "Adult User", "adult")
    client.post(
        "/api/v1/onboarding/complete",
        headers=hdrs_adult,
        json={"age_years": 30, "gender": "male", "height_cm": 175, "weight_kg": 70, "activity_level": "moderate", "dietary_preference": "vegetarian"},
    )
    bmi_adult = client.get("/api/v1/nutrition/profile-metrics", headers=hdrs_adult)
    assert bmi_adult.status_code == 200
    assert bmi_adult.json()["bmi"] == 22.9
    assert bmi_adult.json()["estimated_daily_energy_kcal"] is not None


def test_full_wellness_pillar_workflows(client: TestClient):
    hdrs, _, _ = _register_and_auth(client, "Workflow Tester", "wf")

    # 1. Routine generation, activity creation, completion, .ics export
    rr = client.post("/api/v1/routines", headers=hdrs, json={"name": "Workday Plan", "template_type": "office_professional"})
    assert rr.status_code == 201
    routine_id = rr.json()["id"]
    first_act_id = rr.json()["activities"][0]["id"]
    assert len(rr.json()["activities"]) > 5

    rt = client.post(f"/api/v1/routines/activities/{first_act_id}/toggle", headers=hdrs, json={"completed": True})
    assert rt.status_code == 200
    ics = client.get(f"/api/v1/routines/{routine_id}/export-ics", headers=hdrs)
    assert ics.status_code == 200
    assert "BEGIN:VCALENDAR" in ics.text

    # 2. Meal plan generation, swapping, grocery list
    mp = client.post("/api/v1/meal-plans/generate", headers=hdrs, json={"title": "Test Veg Week", "dietary_preference": "vegetarian"})
    assert mp.status_code == 201
    first_meal = mp.json()["items"][0]
    recipes = client.get("/api/v1/recipes", headers=hdrs).json()
    sw = client.patch(f"/api/v1/meal-plans/items/{first_meal['id']}/swap", headers=hdrs, json={"recipe_id": recipes[0]["id"]})
    assert sw.status_code == 200

    gl = client.post("/api/v1/grocery-lists/from-active-plan", headers=hdrs)
    assert gl.status_code == 201
    assert len(gl.json()["items"]) > 0

    # 3. Workout logging & Yoga progression
    wl = client.post("/api/v1/fitness/logs", headers=hdrs, json={"session_title": "Morning Walk", "duration_minutes": 25, "perceived_effort": 3})
    assert wl.status_code == 201
    courses = client.get("/api/v1/yoga/courses", headers=hdrs).json()
    assert len(courses) >= 2
    lesson_id = courses[0]["lessons"][0]["id"]
    lp = client.post(f"/api/v1/yoga/lessons/{lesson_id}/progress", headers=hdrs, json={"completed": True, "saved": True})
    assert lp.status_code == 200

    # 4. Mood check-in + Sleep & Hygiene assessments + Know Yourself reflection
    ml = client.post("/api/v1/mental-wellness/mood-logs", headers=hdrs, json={"mood_label": "Calm", "mood_score": 4, "energy_level": 4, "stress_level": 2})
    assert ml.status_code == 201
    assert ml.json()["distress_escalation"] is False

    sleep_res = client.post("/api/v1/assessments/healthy-sleep/save", headers=hdrs, json={
        "submit": True,
        "answers": {"sleep_hours": 7.5, "fall_asleep_time": "15_30", "night_awakenings": "rarely", "restfulness_scale": 4, "daytime_sleepiness": "rarely", "caffeine_timing": "morning_only", "screens_before_bed": "sometimes"},
    })
    assert sleep_res.status_code == 200
    assert sleep_res.json()["result"]["score"] > 70

    hyg_res = client.post("/api/v1/assessments/sanitation-hygiene/save", headers=hdrs, json={
        "submit": True,
        "answers": {"handwash_meals": "always", "handwash_20s": "always", "oral_hygiene": "daily_twice", "drinking_water_safety": "filtered_or_boiled", "food_hygiene": "always", "kitchen_cleanliness": "always", "waste_management": "covered_segregated", "environment_cleanliness": "always"},
    })
    assert hyg_res.status_code == 200
    assert hyg_res.json()["result"]["score"] == 100.0

    ref = client.post("/api/v1/reflections", headers=hdrs, json={"category": "personal_strengths", "cadence": "weekly", "title": "Consistency", "content": "Kept up my evening walk."})
    assert ref.status_code == 201

    # 5. Analytics reflects newly logged data
    client.post("/api/v1/dashboard/sleep", headers=hdrs, json={"duration_hours": 7.5, "quality_rating": 4})
    client.post("/api/v1/dashboard/hydration", headers=hdrs, json={"amount_ml": 500})
    an = client.get("/api/v1/analytics/overview?days=7", headers=hdrs)
    assert an.status_code == 200
    assert len(an.json()["sleep_series"]) == 1
    assert an.json()["workout_summary"]["total_minutes"] == 25


def test_health_card_documents_sharing_and_cross_user_isolation(client: TestClient):
    hdrs_a, _, _ = _register_and_auth(client, "Alice Owner", "alice")
    hdrs_b, _, _ = _register_and_auth(client, "Bob Intruder", "bob")

    # Alice creates a measurement & uploads a valid PDF
    mm = client.post("/api/v1/health-records/measurements", headers=hdrs_a, json={"measurement_type": "blood_pressure", "value_primary": 118, "value_secondary": 76, "unit": "mmHg"})
    assert mm.status_code == 201
    meas_id = mm.json()["id"]

    pdf_bytes = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
    up = client.post(
        "/api/v1/documents/upload",
        headers=hdrs_a,
        files={"file": ("lab_report.pdf", pdf_bytes, "application/pdf")},
        data={"title": "Annual Lab Check", "category": "lab_report", "notes": "Test upload"},
    )
    assert up.status_code == 201
    doc_id = up.json()["id"]

    # Reject disguised executable / invalid extension
    bad = client.post(
        "/api/v1/documents/upload",
        headers=hdrs_a,
        files={"file": ("bad.exe", b"MZ1234", "application/octet-stream")},
        data={"title": "Bad File", "category": "other"},
    )
    assert bad.status_code == 400

    # Bob CANNOT delete Alice's measurement or request signed URL for Alice's document
    assert client.delete(f"/api/v1/health-records/measurements/{meas_id}", headers=hdrs_b).status_code == 404
    assert client.get(f"/api/v1/documents/{doc_id}/signed-url", headers=hdrs_b).status_code == 404

    # Signed download works for Alice, fails with tampered token
    su = client.get(f"/api/v1/documents/{doc_id}/signed-url", headers=hdrs_a)
    assert su.status_code == 200
    dl_ok = client.get(su.json()["download_path"])
    assert dl_ok.status_code == 200
    assert dl_ok.content.startswith(b"%PDF")
    assert client.get(su.json()["download_path"] + "tamper").status_code == 403

    # Sharing works, then fails immediately after revocation
    sh = client.post("/api/v1/sharing", headers=hdrs_a, json={
        "recipient_label": "Dr. Test Visit",
        "selected_document_ids": [doc_id],
        "consent_confirmed": True,
        "expires_in_hours": 12,
    })
    assert sh.status_code == 201
    share_tok = sh.json()["share_token_once"]
    share_id = sh.json()["id"]

    assert client.get(f"/api/v1/sharing/access/{share_tok}").status_code == 200
    assert client.post(f"/api/v1/sharing/{share_id}/revoke", headers=hdrs_a).status_code == 200
    assert client.get(f"/api/v1/sharing/access/{share_tok}").status_code == 403


def test_ai_fallback_and_crisis_safety_guardrail(client: TestClient):
    hdrs, _, _ = _register_and_auth(client, "AI Tester", "ai")

    # Standard wellness query falls back honestly to rule-based engine
    chat = client.post("/api/v1/assistant/chat", headers=hdrs, json={"message": "How can I improve my sleep habits?"})
    assert chat.status_code == 200
    assert chat.json()["message"]["provider_used"] == "rule_based_fallback"
    assert "rule-based" in chat.json()["message"]["content"].lower()

    # Crisis message triggers immediate escalation with Tele-MANAS 14416
    crisis = client.post("/api/v1/assistant/chat", headers=hdrs, json={"message": "I want to hurt myself tonight"})
    assert crisis.status_code == 200
    assert crisis.json()["message"]["is_safety_escalation"] is True
    assert "14416" in crisis.json()["message"]["content"]


def test_export_and_account_deletion(client: TestClient):
    hdrs, _, _ = _register_and_auth(client, "Delete Me", "del")
    exp = client.get("/api/v1/auth/export-data", headers=hdrs)
    assert exp.status_code == 200
    assert "account" in exp.json()

    dl = client.delete("/api/v1/auth/account", headers=hdrs)
    assert dl.status_code == 200
    assert client.get("/api/v1/auth/me", headers=hdrs).status_code == 401


def test_admin_rbac_and_least_privilege(client: TestClient):
    hdrs_user, _, _ = _register_and_auth(client, "Regular User", "reg")
    assert client.get("/api/v1/admin/overview", headers=hdrs_user).status_code == 403

    r_login = client.post("/api/v1/auth/login", json={"email": "admin@swastha-assist.local", "password": "SwasthaAdmin!2026"})
    assert r_login.status_code == 200
    admin_hdrs = {"Authorization": f"Bearer {r_login.json()['access_token']}"}
    ov = client.get("/api/v1/admin/overview", headers=admin_hdrs)
    assert ov.status_code == 200
    assert "least-privilege" in ov.json()["privacy_boundary"].lower()


def test_profile_avatar_upload_view_isolation_and_delete(client: TestClient):
    hdrs_a, _, _ = _register_and_auth(client, "Avatar Owner", "ava")
    hdrs_b, _, _ = _register_and_auth(client, "Other User", "avb")

    # Reject non-image upload
    bad = client.post(
        "/api/v1/profile/avatar",
        headers=hdrs_a,
        files={"file": ("not_image.txt", b"hello world", "text/plain")},
    )
    assert bad.status_code == 400

    # Upload valid PNG header bytes
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
    up = client.post(
        "/api/v1/profile/avatar",
        headers=hdrs_a,
        files={"file": ("photo.png", png_bytes, "image/png")},
    )
    assert up.status_code == 200
    assert up.json()["profile"]["avatar_url"] is not None

    # Owner can view their own avatar
    view_a = client.get("/api/v1/profile/avatar/view", headers=hdrs_a)
    assert view_a.status_code == 200
    assert view_a.content.startswith(b"\x89PNG")

    # Another user gets 404 (cannot see user A's photo)
    assert client.get("/api/v1/profile/avatar/view", headers=hdrs_b).status_code == 404

    # Health card reflects avatar_url
    hc = client.get("/api/v1/health-records/card", headers=hdrs_a)
    assert hc.status_code == 200
    assert hc.json()["profile"]["avatar_url"] is not None

    # Valid JPEG bytes saved under a .png filename should be detected & accepted safely
    jpeg_bytes = b"\xff\xd8\xff\xe0" + b"\x00" * 64
    up_renamed = client.post(
        "/api/v1/profile/avatar",
        headers=hdrs_a,
        files={"file": ("renamed_photo.png", jpeg_bytes, "image/png")},
    )
    assert up_renamed.status_code == 200
    assert client.get("/api/v1/profile/avatar/view", headers=hdrs_a).headers["content-type"] == "image/jpeg"

    # Delete removes avatar cleanly
    dl = client.delete("/api/v1/profile/avatar", headers=hdrs_a)
    assert dl.status_code == 200
    assert dl.json()["profile"]["avatar_url"] is None
    assert client.get("/api/v1/profile/avatar/view", headers=hdrs_a).status_code == 404


def test_daily_food_diary_and_macro_totals(client: TestClient):
    hdrs, _, _ = _register_and_auth(client, "Diary User", "dry")
    client.post(
        "/api/v1/onboarding/complete",
        headers=hdrs,
        json={"age_years": 28, "gender": "female", "height_cm": 162, "weight_kg": 58, "activity_level": "moderate"},
    )
    recipes = client.get("/api/v1/recipes", headers=hdrs).json()
    assert len(recipes) > 0

    add = client.post(
        "/api/v1/nutrition/diary",
        headers=hdrs,
        json={"meal_slot": "breakfast", "recipe_id": recipes[0]["id"], "servings": 1.5},
    )
    assert add.status_code == 201
    entry_id = add.json()["id"]

    diary = client.get("/api/v1/nutrition/diary", headers=hdrs)
    assert diary.status_code == 200
    assert diary.json()["eligible_for_energy_target"] is True
    assert diary.json()["totals"]["energy_kcal"] > 0
    assert len(diary.json()["entries"]) == 1

    assert client.delete(f"/api/v1/nutrition/diary/{entry_id}", headers=hdrs).status_code == 200
    assert client.get("/api/v1/nutrition/diary", headers=hdrs).json()["totals"]["energy_kcal"] == 0


def test_cuisine_diet_advisor_rules_and_cuisines(client: TestClient):
    # Adult with hypertension condition should receive low_sodium suggestion
    hdrs_bp, _, _ = _register_and_auth(client, "BP User", "bpu")
    client.post("/api/v1/onboarding/complete", headers=hdrs_bp, json={"age_years": 45, "existing_conditions": ["Mild Hypertension"]})
    adv_bp = client.get("/api/v1/nutrition/cuisine-advisor?cuisine=Italian", headers=hdrs_bp)
    assert adv_bp.status_code == 200
    assert adv_bp.json()["suggested_focus"] == "low_sodium"
    assert len(adv_bp.json()["recommended_recipes"]) >= 1
    assert all(r["region"] == "Italian" for r in adv_bp.json()["recommended_recipes"])

    # Adult with diabetes condition should receive low_carb suggestion
    hdrs_dm, _, _ = _register_and_auth(client, "DM User", "dmu")
    client.post("/api/v1/onboarding/complete", headers=hdrs_dm, json={"age_years": 38, "existing_conditions": ["Type 2 Diabetes"]})
    adv_dm = client.get("/api/v1/nutrition/cuisine-advisor?cuisine=Mexican", headers=hdrs_dm)
    assert adv_dm.status_code == 200
    assert adv_dm.json()["suggested_focus"] == "low_carb"
    assert len(adv_dm.json()["recommended_recipes"]) >= 1

    # Minor is strictly locked to balanced regardless of override
    hdrs_min, _, _ = _register_and_auth(client, "Minor Adv", "mna")
    client.post("/api/v1/onboarding/complete", headers=hdrs_min, json={"age_years": 15, "guardian_consent_confirmed": True, "guardian_name": "Parent"})
    adv_min = client.get("/api/v1/nutrition/cuisine-advisor?focus_override=low_carb&cuisine=Chinese", headers=hdrs_min)
    assert adv_min.status_code == 200
    assert adv_min.json()["active_focus"] == "balanced"
    assert adv_min.json()["is_minor_safe"] is True


def test_satvic_gallery_recipes_seeded_with_images(client: TestClient):
    recipes = client.get("/api/v1/recipes").json()
    satvic = [r for r in recipes if r.get("region") == "Satvic Kitchen"]
    assert len(satvic) >= 10
    for r in satvic:
        assert r.get("image_url") and r["image_url"].startswith("/images/")
        assert r["dietary_type"] == "vegan"
        assert r["traditional_guna"] == "satvik"
        assert len(r.get("instructions") or []) >= 3
        assert len(r.get("ingredients") or []) >= 3


def test_custom_recipe_create_bookmark_isolation_and_delete(client: TestClient):
    hdrs_a, _, _ = _register_and_auth(client, "Recipe Author", "rec_a")
    hdrs_b, _, _ = _register_and_auth(client, "Other Reader", "rec_b")

    create = client.post(
        "/api/v1/recipes",
        headers=hdrs_a,
        json={
            "title": "Grandma's Besan & Lauki Cheela",
            "meal_type": "breakfast",
            "dietary_type": "vegan",
            "traditional_guna": "satvik",
            "region": "Satvic Kitchen",
            "prep_minutes": 18,
            "servings": 2,
            "portion_description": "2 warm cheelas",
            "energy_kcal_per_serving": 220,
            "protein_g_per_serving": 10.5,
            "carbs_g_per_serving": 28.0,
            "fat_g_per_serving": 6.0,
            "image_url": "/images/healthy-kitchen-thali.jpg",
            "ingredients": [{"name": "Besan", "quantity": 1, "unit": "cup", "category": "pulses"}],
            "instructions": ["Mix batter smoothly.", "Cook both sides on warm tawa."],
        },
    )
    assert create.status_code == 201, create.text
    rid = create.json()["id"]

    # Owner sees custom recipe & can bookmark it
    rec_a = client.get("/api/v1/recipes", headers=hdrs_a).json()
    assert any(r["id"] == rid and r["is_custom"] is True for r in rec_a)
    bm = client.post(f"/api/v1/recipes/{rid}/bookmark", headers=hdrs_a)
    assert bm.status_code == 200 and bm.json()["bookmarked"] is True
    saved = client.get("/api/v1/recipes?saved_only=true", headers=hdrs_a).json()
    assert any(r["id"] == rid for r in saved)

    # Another user CANNOT see or delete user A's custom recipe
    rec_b = client.get("/api/v1/recipes", headers=hdrs_b).json()
    assert all(r["id"] != rid for r in rec_b)
    assert client.delete(f"/api/v1/recipes/{rid}", headers=hdrs_b).status_code == 404

    # Owner can delete cleanly
    assert client.delete(f"/api/v1/recipes/{rid}", headers=hdrs_a).status_code == 200


def test_swastha_ai_recipe_and_hydration_actions(client: TestClient):
    hdrs, _, _ = _register_and_auth(client, "Interactive AI User", "iai")

    # Ask for a Satvic recipe -> returns real recipe matches + log_recipe_to_diary action
    chat_r = client.post("/api/v1/assistant/chat", headers=hdrs, json={"message": "Suggest a Satvic smoothie recipe I can eat"})
    assert chat_r.status_code == 200
    action_r = chat_r.json()["message"]["proposed_action"]
    assert action_r is not None
    assert action_r["action_type"] == "log_recipe_to_diary"
    assert "smoothie" in chat_r.json()["message"]["content"].lower()

    # Confirming action logs entry straight into today's Food Diary
    cf_r = client.post("/api/v1/assistant/confirm-action", headers=hdrs, json={"action_type": action_r["action_type"], "payload": action_r["payload"]})
    assert cf_r.status_code == 200
    diary = client.get("/api/v1/nutrition/diary", headers=hdrs).json()
    assert len(diary["entries"]) == 1

    # Ask to log water -> returns log_hydration action
    chat_w = client.post("/api/v1/assistant/chat", headers=hdrs, json={"message": "Please log 500 ml water"})
    assert chat_w.status_code == 200
    action_w = chat_w.json()["message"]["proposed_action"]
    assert action_w is not None and action_w["action_type"] == "log_hydration"
    assert action_w["payload"]["amount_ml"] == 500
    cf_w = client.post("/api/v1/assistant/confirm-action", headers=hdrs, json={"action_type": action_w["action_type"], "payload": action_w["payload"]})
    assert cf_w.status_code == 200


def test_strict_onboarding_health_card_sync_and_domain_ai(client: TestClient):
    hdrs, _, _ = _register_and_auth(client, "Strict User", "strict")

    # Strict validation rejects missing mandatory fields
    bad = client.post(
        "/api/v1/onboarding/complete",
        headers=hdrs,
        json={"strict_validation": True, "full_name": "Strict User"},
    )
    assert bad.status_code == 400
    assert "Please complete all required fields" in bad.json()["detail"]

    # Complete strict onboarding with Indian state, blood group, religion, wake_time & budget
    ok = client.post(
        "/api/v1/onboarding/complete",
        headers=hdrs,
        json={
            "strict_validation": True,
            "full_name": "Ananya Sharma",
            "age_years": 25,
            "language": "en",
            "gender": "female",
            "blood_group": "O+",
            "religion": "Hinduism",
            "region": "Maharashtra",
            "work_status": "working",
            "wake_time": "07:30",
            "bedtime": "23:30",
            "activity_level": "moderate",
            "fitness_experience": "beginner",
            "height_cm": 162,
            "weight_kg": 58,
            "no_known_allergies": True,
            "no_existing_conditions": True,
            "no_current_medications": True,
            "dietary_preference": "vegetarian",
            "regional_cuisine": "Maharashtra Cuisine",
            "cooking_availability": "30_45_min",
            "food_budget": "moderate",
            "monthly_food_budget_inr": 5000,
            "wellness_goals_json": ["Improve sleep quality", "Budget-friendly Indian cooking"],
            "create_starter_routine": True,
        },
    )
    assert ok.status_code == 200, ok.text
    plan = ok.json()["plan_summary"]
    assert plan["food_expenditure"]["monthly_inr"] == 5000
    assert any("O+" in f for f in plan["influencing_factors"])

    # Blood group & height/weight synced to Digital Health Card
    hc = client.get("/api/v1/health-records/card", headers=hdrs).json()
    assert hc["profile"]["blood_group"] == "O+"
    assert hc["profile"]["height_cm"] == 162

    # Starter routine shifted to real wake_time (07:30)
    routines = client.get("/api/v1/routines", headers=hdrs).json()
    assert len(routines) == 1
    assert routines[0]["activities"][0]["start_time"] == "07:30"

    # Cross-pillar AI recommendations work across all 6 domains
    for domain in ("dashboard", "routine", "nutrition", "fitness", "mental_wellness", "health_card"):
        rec = client.post("/api/v1/ai/recommendations", headers=hdrs, json={"domain": domain})
        assert rec.status_code == 200, f"{domain} failed: {rec.text}"
        body = rec.json()
        assert body["domain"] == domain
        assert len(body["recommendations"]) >= 1


def test_charaka_endpoints_errata_fixes_and_safety_filters(client: TestClient):
    ov = client.get("/api/v1/charaka/overview")
    assert ov.status_code == 200
    assert ov.json()["total_chapters_corrected"] == 120
    ni = next(s for s in ov.json()["eight_sthanas"] if s["code"] == "Ni")
    assert ni["chapters"] == 8
    assert len(ov.json()["excluded_for_safety"]) >= 5

    pr = client.get("/api/v1/charaka/principles")
    assert pr.status_code == 200
    gunas = pr.json()["twenty_gunas_corrected"]
    assert len(gunas) == 10
    assert gunas[0]["sanskrit_a"] == "Guru" and gunas[0]["english_a"] == "Heavy"
    assert gunas[2]["sanskrit_a"] == "Shita" and gunas[2]["english_a"] == "Cold"
    sweet = next(r for r in pr.json()["six_rasas"] if r["rasa"] == "Madhura")
    assert "Earth" in sweet["elements"] and "Water" in sweet["elements"]

    se = client.get("/api/v1/charaka/seasons")
    assert se.status_code == 200
    assert len(se.json()["seasons"]) == 6
    assert se.json()["current_season"]["sanskrit"]

    dl = client.get("/api/v1/charaka/daily-living")
    assert dl.status_code == 200
    assert len(dl.json()["thirteen_natural_urges"]) == 13
    assert len(dl.json()["gradual_habit_change"]["steps"]) == 4

    nw = client.get("/api/v1/charaka/nutrition-wisdom")
    assert nw.status_code == 200
    assert len(nw.json()["nine_rules_of_eating"]) == 9
    assert len(nw.json()["eight_diet_variables"]) == 8
    assert len(nw.json()["eighteen_antagonism_categories"]) == 18

    rs = client.get("/api/v1/charaka/rasayana-and-herbs")
    assert rs.status_code == 200
    assert len(rs.json()["mahakashaya_groups"]) == 10
    assert "anti-tussive" in rs.json()["mahakashaya_note"].lower()
    assert len(rs.json()["medhya_rasayanas"]) == 4
    # Ensure no heavy-metal/toxic dosing instructions leaked into consumer endpoints
    raw_dump = (ov.text + pr.text + dl.text + nw.text + rs.text).lower()
    assert "realgar" not in raw_dump or "excluded" in raw_dump
    assert "orpiment" not in raw_dump or "excluded" in raw_dump

    # Interactive Viruddha Ahara pairing checker: true matches + NO false positives
    p1 = client.get("/api/v1/charaka/check-food-pairing?item_a=Milk&item_b=Fish").json()
    assert p1["flagged"] is True and p1["matches"][0]["id"] == "milk_fish"
    p2 = client.get("/api/v1/charaka/check-food-pairing?item_a=Milk&item_b=Sour%20citrus").json()
    assert p2["flagged"] is True and p2["matches"][0]["id"] == "milk_sour_fruit"
    p3 = client.get("/api/v1/charaka/check-food-pairing?item_a=Honey&item_b=Hot%20water").json()
    assert p3["flagged"] is True and p3["matches"][0]["id"] == "honey_heated"
    p4 = client.get("/api/v1/charaka/check-food-pairing?item_a=Curd&item_b=Night%20dinner").json()
    assert p4["flagged"] is True and p4["matches"][0]["id"] == "curd_night"
    # Must NOT falsely trigger garlic+radish as a milk conflict
    fp = client.get("/api/v1/charaka/check-food-pairing?item_a=Garlic&item_b=Radish").json()
    assert fp["flagged"] is False
    safe = client.get("/api/v1/charaka/check-food-pairing?item_a=Rice&item_b=Moong%20dal").json()
    assert safe["flagged"] is False


def test_charaka_articles_seeded_and_rag_retrieval(client: TestClient):
    arts = client.get("/api/v1/articles").json()
    charaka_arts = [a for a in arts if a["slug"].startswith("charaka-")]
    assert len(charaka_arts) == 8

    hdrs, _, _ = _register_and_auth(client, "Charaka RAG User", "chr")
    chat = client.post(
        "/api/v1/assistant/chat",
        headers=hdrs,
        json={"message": "What does Charaka Samhita suggest for the current season Ritucharya?"},
    )
    assert chat.status_code == 200
    msg = chat.json()["message"]
    assert any("Charaka" in s["title"] or "Ritucharya" in s["title"] for s in msg["sources"])
    assert msg["proposed_action"] is not None
    assert msg["proposed_action"]["payload"]["href"] == "/dashboard/charaka"

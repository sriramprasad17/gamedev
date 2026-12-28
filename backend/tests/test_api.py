import os
import sys
import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT_DIR = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import create_app  # noqa: E402
from app.extensions import db, revoked_tokens  # noqa: E402
from app.models import LearningTask, AssessmentQuestion, AssessmentAttempt  # noqa: E402
from database.seed import seed_all  # noqa: E402


@pytest.fixture
def app():
    revoked_tokens.clear()
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        seed_all(include_demo_data=True)
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register_and_token(client, email="student1@test.edu", password="Password123"):
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test Student",
            "email": email,
            "password": password,
            "institution": "Test Institute",
            "experience_level": "complete_beginner",
        },
    )
    assert resp.status_code == 201, resp.get_json()
    return resp.get_json()["access_token"], resp.get_json()["user"]


def login_token(client, email, password):
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.get_json()
    return resp.get_json()["access_token"]


def test_health_and_seeded_curriculum(client):
    assert client.get("/api/health").status_code == 200
    fws = client.get("/api/frameworks").get_json()["frameworks"]
    assert len(fws) == 4
    slugs = {f["slug"] for f in fws}
    assert slugs == {"unity", "unreal-engine", "godot", "cocos2d"}
    for f in fws:
        assert f["module_count"] == 5
        assert f["task_count"] == 5
        assert f["pre_test_count"] == 5
        assert f["post_test_count"] == 5


def test_auth_flow_and_revocation(client):
    # Weak password rejected
    bad = client.post(
        "/api/auth/register",
        json={"full_name": "Weak", "email": "weak@test.edu", "password": "abc"},
    )
    assert bad.status_code == 400

    token, user = register_and_token(client)
    assert user["role"] == "student"
    assert user["is_demo"] is False
    assert "password_hash" not in user

    # Duplicate email rejected
    dup = client.post(
        "/api/auth/register",
        json={
            "full_name": "Dup",
            "email": "student1@test.edu",
            "password": "Password123",
        },
    )
    assert dup.status_code == 409

    # Protected /me works
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.get_json()["user"]["email"] == "student1@test.edu"

    # Wrong password rejected
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "student1@test.edu", "password": "WrongPassword9"},
    )
    assert bad_login.status_code == 401

    # Logout revokes JWT
    logout = client.post(
        "/api/auth/logout", headers={"Authorization": f"Bearer {token}"}
    )
    assert logout.status_code == 200
    after_logout = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert after_logout.status_code == 401


def test_profile_update_and_password_change(client):
    token, _ = register_and_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    upd = client.put(
        "/api/users/profile",
        headers=headers,
        json={
            "full_name": "Updated Student",
            "institution": "CSE Dept",
            "experience_level": "some_programming",
            "bio": "Exploring game engines",
        },
    )
    assert upd.status_code == 200
    assert upd.get_json()["user"]["full_name"] == "Updated Student"

    pw = client.put(
        "/api/users/change-password",
        headers=headers,
        json={"current_password": "Password123", "new_password": "NewPassword456"},
    )
    assert pw.status_code == 200
    new_tok = login_token(client, "student1@test.edu", "NewPassword456")
    assert new_tok


def test_task_not_auto_completed_and_session_tracking(client, app):
    token, _ = register_and_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    with app.app_context():
        godot_task = LearningTask.query.filter_by(task_number=1).first()
        task_id = godot_task.id

    # Viewing task does NOT mark started or completed
    view = client.get(f"/api/tasks/{task_id}", headers=headers)
    assert view.status_code == 200
    assert view.get_json()["task"]["progress"]["status"] == "not_started"

    # Start task creates active session
    start = client.post(f"/api/tasks/{task_id}/start", headers=headers)
    assert start.status_code == 200
    assert start.get_json()["progress"]["status"] == "in_progress"
    sess_id = start.get_json()["session"]["id"]

    # Heartbeat caps inflated delta
    hb = client.post(
        f"/api/sessions/{sess_id}/heartbeat",
        headers=headers,
        json={"delta_seconds": 99999},
    )
    assert hb.status_code == 200
    assert hb.get_json()["added_seconds"] <= 60

    # Complete requires difficulty rating 1..5
    bad_comp = client.post(
        f"/api/tasks/{task_id}/complete", headers=headers, json={}
    )
    assert bad_comp.status_code == 400

    comp = client.post(
        f"/api/tasks/{task_id}/complete",
        headers=headers,
        json={
            "difficulty_rating": 2,
            "submission_notes": "Installed and tested starter project cleanly.",
        },
    )
    assert comp.status_code == 200
    data = comp.get_json()
    assert data["progress"]["status"] == "completed"
    assert data["framework_progress_percentage"] == 20.0  # 1/5 = 20%

    dash = client.get("/api/analytics/dashboard", headers=headers).get_json()
    assert dash["summary"]["completed_tasks"] == 1
    assert dash["summary"]["overall_progress_percentage"] == 5.0  # 1/20 = 5%


def test_assessments_hide_answers_and_preserve_attempts(client, app):
    token, _ = register_and_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    q_resp = client.get(
        "/api/assessments/framework/godot/questions?type=pre", headers=headers
    )
    assert q_resp.status_code == 200
    questions = q_resp.get_json()["questions"]
    assert len(questions) == 5
    # Correct options must NOT leak before submission
    assert "correct_option" not in questions[0]

    with app.app_context():
        correct_map = {
            str(q.id): q.correct_option
            for q in AssessmentQuestion.query.filter_by(
                framework_id=questions[0]["framework_id"], assessment_type="pre"
            ).all()
        }

    # Attempt 1: partial answers rejected
    partial = dict(list(correct_map.items())[:2])
    bad = client.post(
        "/api/assessments/submit",
        headers=headers,
        json={
            "framework_slug": "godot",
            "assessment_type": "pre",
            "answers": partial,
        },
    )
    assert bad.status_code == 400

    # Attempt 1: all correct -> 100%
    sub1 = client.post(
        "/api/assessments/submit",
        headers=headers,
        json={
            "framework_slug": "godot",
            "assessment_type": "pre",
            "answers": correct_map,
            "time_taken_seconds": 120,
        },
    )
    assert sub1.status_code == 201
    assert sub1.get_json()["attempt"]["attempt_number"] == 1
    assert sub1.get_json()["attempt"]["percentage"] == 100.0

    # Attempt 2: creates new row instead of overwriting Attempt 1
    wrong_map = {
        k: ("A" if v != "A" else "B") for k, v in correct_map.items()
    }
    sub2 = client.post(
        "/api/assessments/submit",
        headers=headers,
        json={
            "framework_slug": "godot",
            "assessment_type": "pre",
            "answers": wrong_map,
            "time_taken_seconds": 95,
        },
    )
    assert sub2.status_code == 201
    assert sub2.get_json()["attempt"]["attempt_number"] == 2
    assert sub2.get_json()["attempt"]["percentage"] == 0.0

    attempts = client.get(
        "/api/assessments/attempts?framework=godot", headers=headers
    ).get_json()["attempts"]
    assert len(attempts) == 2


def test_comparison_separates_real_and_demo_data(client):
    # Real scope has zero student activity initially
    real_cmp = client.get("/api/analytics/comparison?data_scope=real").get_json()
    assert real_cmp["dataset_info"]["has_records"] is False
    assert real_cmp["dataset_info"]["demo_student_count"] == 5

    # Demo scope shows clearly labelled demo data
    demo_cmp = client.get("/api/analytics/comparison?data_scope=demo").get_json()
    assert demo_cmp["dataset_info"]["has_records"] is True
    assert len(demo_cmp["frameworks"]) == 4
    for fw in demo_cmp["frameworks"]:
        assert fw["participant_count"] == 5
        assert fw["avg_completion_percentage"] is not None


def test_feedback_and_admin_rbac(client):
    stu_token, _ = register_and_token(client)
    stu_headers = {"Authorization": f"Bearer {stu_token}"}

    # Submit feedback
    fb = client.post(
        "/api/feedback",
        headers=stu_headers,
        json={
            "framework_slug": "unity",
            "overall_rating": 4,
            "difficulty_rating": 3,
            "learning_experience": "Unity felt structured and clear once prefabs clicked.",
            "challenges_faced": "Initial editor install took several minutes.",
            "suggestions": "Add a quick C# syntax recap.",
        },
    )
    assert fb.status_code == 201
    fb_id = fb.get_json()["feedback"]["id"]
    assert client.get("/api/feedback/mine", headers=stu_headers).status_code == 200

    # Student MUST receive 403 on admin endpoints
    assert client.get("/api/admin/overview", headers=stu_headers).status_code == 403
    assert client.get("/api/admin/users", headers=stu_headers).status_code == 403

    # Admin login succeeds
    admin_tok = login_token(client, "admin@gamelearn.edu", "ChangeMeAdmin!2026")
    admin_headers = {"Authorization": f"Bearer {admin_tok}"}
    overview = client.get("/api/admin/overview", headers=admin_headers)
    assert overview.status_code == 200
    assert overview.get_json()["stats"]["total_frameworks"] == 4
    assert overview.get_json()["stats"]["total_modules"] == 20
    assert overview.get_json()["stats"]["total_tasks"] == 20

    # Student deletes own feedback
    assert client.delete(f"/api/feedback/{fb_id}", headers=stu_headers).status_code == 200


import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.main import app
from database import db
from services.token_service import create_access_token


@pytest.fixture
def api_setup(tmp_path, monkeypatch):
    # Use a temporary database instead of the real project database.
    test_db_path = tmp_path / "test_studymate.db"
    monkeypatch.setattr(db, "DATABASE_PATH", test_db_path)

    with TestClient(app) as client:
        # Create test users.
        with db.get_db() as conn:
            conn.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role, email_verified)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Test Student", "student@test.com", "test-hash", "Student", 1)
            )

            conn.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role, email_verified)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Test Admin", "admin@test.com", "test-hash", "Admin", 1)
            )

            student_id = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                ("student@test.com",)
            ).fetchone()["id"]

            admin_id = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                ("admin@test.com",)
            ).fetchone()["id"]

        yield {
            "client": client,
            "student_token": create_access_token(student_id),
            "admin_token": create_access_token(admin_id),
        }


def test_health_endpoint(api_setup):
    response = api_setup["client"].get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_protected_endpoint_without_token(api_setup):
    response = api_setup["client"].get("/auth/me")

    assert response.status_code == 401


def test_protected_endpoint_with_invalid_token(api_setup):
    response = api_setup["client"].get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_student_can_access_own_account(api_setup):
    response = api_setup["client"].get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {api_setup['student_token']}"
        }
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "student@test.com"


def test_student_cannot_access_admin_endpoint(api_setup):
    response = api_setup["client"].get(
        "/admin/users",
        headers={
            "Authorization": f"Bearer {api_setup['student_token']}"
        }
    )

    assert response.status_code == 403


def test_admin_can_access_admin_endpoint(api_setup):
    response = api_setup["client"].get(
        "/admin/users",
        headers={
            "Authorization": f"Bearer {api_setup['admin_token']}"
        }
    )

    assert response.status_code == 200
    assert "users" in response.json()


def test_chat_history_is_isolated_between_users(api_setup):
    client = api_setup["client"]

    student_headers = {
        "Authorization": f"Bearer {api_setup['student_token']}"
    }

    admin_headers = {
        "Authorization": f"Bearer {api_setup['admin_token']}"
    }

    save_response = client.post(
        "/chat/messages",
        headers=student_headers,
        json={
            "role": "user",
            "message": "This is a private test message."
        }
    )

    assert save_response.status_code == 200

    student_history = client.get(
        "/chat/history",
        headers=student_headers
    )

    admin_history = client.get(
        "/chat/history",
        headers=admin_headers
    )

    assert student_history.status_code == 200
    assert len(student_history.json()["messages"]) == 1

    assert admin_history.status_code == 403


def test_invalid_chat_request_returns_422(api_setup):
    response = api_setup["client"].post(
        "/chat/messages",
        headers={
            "Authorization": f"Bearer {api_setup['student_token']}"
        },
        json={"role": "user"}
    )

    assert response.status_code == 422

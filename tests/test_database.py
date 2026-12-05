import sys
from pathlib import Path

import pytest

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database import db

@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """Use a temporary database instead of the real project database."""
    test_db_path = tmp_path / "test_studymate.db"

    monkeypatch.setattr(db, "DATABASE_PATH", test_db_path)

    db.init_db()

    return test_db_path


def create_test_user(name, email):
    """Create a test user and return its ID."""
    with db.get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, "test_password_hash")
        )

        return cursor.lastrowid


def test_database_initialization(test_database):
    with db.get_db() as conn:
        tables = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

    table_names = {row["name"] for row in tables}

    assert "users" in table_names
    assert "career_history" in table_names
    assert "chat_history" in table_names
    assert "study_tasks" in table_names
    assert "user_activity" in table_names


def test_career_history_save_and_retrieve(test_database):
    user_id = create_test_user("Test User", "test@example.com")

    db.save_career_guidance(
        user_id,
        "Technology",
        "Python, Java",
        "BCA",
        "Software Developer"
    )

    history = db.get_career_history(user_id)

    assert len(history) == 1
    assert history[0]["interests"] == "Technology"
    assert history[0]["skills"] == "Python, Java"
    assert history[0]["career_result"] == "Software Developer"


def test_career_history_user_isolation(test_database):
    user1 = create_test_user("User One", "one@example.com")
    user2 = create_test_user("User Two", "two@example.com")

    db.save_career_guidance(
        user1,
        "Programming",
        "Python",
        "BCA",
        "Developer"
    )

    assert len(db.get_career_history(user1)) == 1
    assert len(db.get_career_history(user2)) == 0


def test_clear_career_history_only_affects_owner(test_database):
    user1 = create_test_user("User One", "one@example.com")
    user2 = create_test_user("User Two", "two@example.com")

    db.save_career_guidance(
        user1, "IT", "Python", "BCA", "Developer"
    )
    db.save_career_guidance(
        user2, "Design", "UI/UX", "BCA", "Designer"
    )

    deleted_count = db.clear_career_history(user1)

    assert deleted_count == 1
    assert db.get_career_history(user1) == []
    assert len(db.get_career_history(user2)) == 1


def test_study_task_user_isolation(test_database):
    user1 = create_test_user("User One", "one@example.com")
    user2 = create_test_user("User Two", "two@example.com")

    task_id = db.add_study_task(
        user1,
        "Python",
        "Functions",
        "2026-12-10",
        "High"
    )

    assert len(db.get_study_tasks(user1)) == 1
    assert db.get_study_tasks(user2) == []

    updated = db.update_study_task(
        task_id,
        user2,
        "Java",
        "Loops",
        "2026-12-12",
        "Medium",
        "Completed"
    )

    deleted = db.delete_study_task(task_id, user2)

    assert updated is False
    assert deleted is False
    assert len(db.get_study_tasks(user1)) == 1


def test_negative_study_duration_is_rejected(test_database):
    user_id = create_test_user("Test User", "test@example.com")

    with pytest.raises(ValueError):
        db.add_study_session(user_id, -10)


def test_chat_history_isolation(test_database):
    user1 = create_test_user("User One", "one@example.com")
    user2 = create_test_user("User Two", "two@example.com")

    db.save_chat_message(user1, "user", "Explain Python")

    history1 = db.get_chat_history(user1)
    history2 = db.get_chat_history(user2)

    assert len(history1) == 1
    assert history1[0]["message"] == "Explain Python"
    assert history2 == []

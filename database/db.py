import sqlite3
from contextlib import contextmanager,closing

from config import DATABASE_PATH


def init_db():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with closing(sqlite3.connect(DATABASE_PATH)) as conn, conn:
        conn.execute("PRAGMA foreign_keys = ON")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'Student',
                email_verified INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS otp_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL COLLATE NOCASE,
                otp_hash TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                verified INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                activity_type TEXT NOT NULL,
                title TEXT,
                details TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                duration_minutes INTEGER NOT NULL DEFAULT 0,
                started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_otp_email
            ON otp_codes(email)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_activity_user
            ON user_activity(user_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_user
            ON study_sessions(user_id)
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS pdf_chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        user_id INTEGER NOT NULL,

        pdf_name TEXT NOT NULL,

        question TEXT NOT NULL,

        answer TEXT NOT NULL,

        created_at TEXT NOT NULL
            DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(user_id)
            REFERENCES users(id)
            ON DELETE CASCADE
        )     
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_pdf_chat_user
            ON pdf_chat_history(user_id)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            notes_type TEXT NOT NULL,
            length TEXT NOT NULL,
            notes TEXT NOT NULL,
            
            create_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(user_id)
                REFERENCES users(id)
                ON DELETE CASCADE    
            )""")

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_notes_history_user
            ON notes_history(user_id)""")
        

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_user
            ON chat_history(user_id)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL,

                topic TEXT NOT NULL,

                difficulty TEXT NOT NULL,

                total_questions INTEGER NOT NULL,

                score INTEGER NOT NULL,

                quiz_data TEXT NOT NULL,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_quizzes_user
            ON quizzes(user_id)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS coding_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL,

                role TEXT NOT NULL
                    CHECK(role IN ('user', 'assistant')),

                message TEXT NOT NULL,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_coding_history_user
            ON coding_history(user_id)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                topic TEXT NOT NULL,
                due_date TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'Medium'
                    CHECK(priority IN ('Low', 'Medium', 'High')),
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK(status IN ('Pending', 'Completed')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_study_tasks_user
            ON study_tasks(user_id)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS research_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('user', 'assistant')),
                topic TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_research_history_user
            ON research_history(user_id)
        """)


        conn.execute("""
            CREATE TABLE IF NOT EXISTS career_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                interests TEXT NOT NULL,
                skills TEXT NOT NULL,
                education_level TEXT NOT NULL,
                career_result TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_career_history_user
            ON career_history(user_id)
        """)


@contextmanager
def get_db():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def add_activity(
    user_id,
    activity_type,
    title,
    details=""
):
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO user_activity
            (
                user_id,
                activity_type,
                title,
                details
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                activity_type,
                title,
                details
            )
        )


def add_study_session(
    user_id,
    duration_minutes
):
    if duration_minutes < 0:
        raise ValueError("Duration cannot be negative.")

    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO study_sessions
            (
                user_id,
                duration_minutes
            )
            VALUES (?, ?)
            """,
            (
                user_id,
                duration_minutes
            )
        )


def get_dashboard_stats(user_id):
    with get_db() as conn:
        chats = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM user_activity
            WHERE user_id = ?
            AND activity_type = 'chat'
            """,
            (user_id,)
        ).fetchone()["count"]

        pdfs = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM user_activity
            WHERE user_id = ?
            AND activity_type = 'pdf'
            """,
            (user_id,)
        ).fetchone()["count"]

        quizzes = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM user_activity
            WHERE user_id = ?
            AND activity_type = 'quiz'
            """,
            (user_id,)
        ).fetchone()["count"]

        study_minutes = conn.execute(
            """
            SELECT COALESCE(
                SUM(duration_minutes),
                0
            ) AS total
            FROM study_sessions
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()["total"]

        study_hours = round(
            study_minutes / 60,
            1
        )

        return {
            "chats": chats,
            "pdfs": pdfs,
            "quizzes": quizzes,
            "study_hours": study_hours
        }


def get_recent_activity(
    user_id,
    limit=10
):
    limit = max(
        1,
        min(int(limit), 50)
    )

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT
                activity_type,
                title,
                details,
                created_at
            FROM user_activity
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                user_id,
                limit
            )
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]


def get_user_by_id(user_id):
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT
                id,
                name,
                email,
                role,
                email_verified,
                created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if row:
            return dict(row)

        return None


def get_activity_count(
    user_id,
    activity_type
):
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM user_activity
            WHERE user_id = ?
            AND activity_type = ?
            """,
            (
                user_id,
                activity_type
            )
        ).fetchone()

        return row["count"]


def delete_user_activity(user_id):
    with get_db() as conn:
        conn.execute(
            """
            DELETE FROM user_activity
            WHERE user_id = ?
            """,
            (user_id,)
        )
# =========================================================
# CHAT HISTORY
# =========================================================

def save_chat_message(
    user_id,
    role,
    message
):

    with get_db() as conn:

        conn.execute(
            """
            INSERT INTO chat_history
            (
                user_id,
                role,
                message
            )
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                role,
                message
            )
        )


def get_chat_history(
    user_id,
    limit=50
):

    limit = max(
        1,
        min(int(limit), 100)
    )

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT
                role,
                message,
                created_at

            FROM chat_history

            WHERE user_id = ?

            ORDER BY id ASC

            LIMIT ?
            """,
            (
                user_id,
                limit
            )
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]


def clear_chat_history(
    user_id
):

    with get_db() as conn:

        conn.execute(
            """
            DELETE FROM chat_history

            WHERE user_id = ?
            """,
            (user_id,)
        )


def get_chat_count(
    user_id
):

    with get_db() as conn:

        row = conn.execute(
            """
            SELECT COUNT(*) AS count

            FROM chat_history

            WHERE user_id = ?

            AND role = 'user'
            """,
            (user_id,)
        ).fetchone()

        return row["count"]



# =========================================================
# PDF CHAT HISTORY
# =========================================================


def save_pdf_chat_message (user_id,pdf_name,question,answer):
    with get_db() as conn :

        conn.execute(
            """
            INSERT INTO pdf_chat_history (
            user_id,pdf_name,question,answer
            )

            VALUES(?,?,?,?) """,
            (
                user_id,pdf_name,question,answer
            )
        )
def get_pdf_chat_history(user_id,limit=50):
    limit = max(1,min(int(limit),100))

    with get_db() as conn:

        rows = conn.execute(
        """
        SELECT 
        id,pdf_name,question,answer,
        created_at
        FROM pdf_chat_history
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (
            user_id,limit
        )
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

def clear_PDF_chat_history(user_id):
    with get_db() as conn:

        conn.execute("""
        DELETE FROM pdf_chat_history
        WHERE user_id = ?
        """,
        (user_id,)
        )

def get_pdf_chat_count(user_id):
    with get_db() as conn:

        row = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM pdf_chat_history
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        return row["count"]



# =========================================================
# NOTES CHAT HISTORY
# =========================================================

def save_notes_history(user_id,topic,notes_type,length,notes):
    with get_db() as conn:
        
        conn.execute("""
            INSERT INTO notes_history(
            user_id,topic,notes_type,length,notes
            )
             VALUES (?,?,?,?,?)
            """,
            (
                user_id,topic,notes_type,length,notes
            )
        )

def get_notes_history(user_id,limit=20):
    limit = max(1,min(int(limit),50))

    with get_db() as conn:

        rows = conn.execute("""
             SELECT 
             id,topic,notes_type,length,notes,create_at
             FROM notes_history
             WHERE user_id = ?
             ORDER BY id DESC
             LIMIT ?
            """,
            (
                user_id,limit
            )
            ).fetchall()

        return [
            dict(row)
            for row in rows
        ]
def clear_notes_history(user_id):
    with get_db() as conn:

        conn.execute("""
            DELETE FROM notes_history
            WHERE user_id = ?
            """,
            (user_id,))
# =========================================================
# ADMIN DASHBOARD
# =========================================================

def get_admin_dashboard_stats():
    with get_db() as conn:

        total_users = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        students = conn.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'Student'"
        ).fetchone()[0]

        teachers = conn.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'Teacher'"
        ).fetchone()[0]

        admins = conn.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'Admin'"
        ).fetchone()[0]

        total_activities = conn.execute(
            "SELECT COUNT(*) FROM user_activity"
        ).fetchone()[0]

        return {
            "total_users": total_users,
            "students": students,
            "teachers": teachers,
            "admins": admins,
            "total_activities": total_activities,
        }


def get_all_users(limit=100):
    limit = max(1, min(int(limit), 500))

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                name,
                email,
                role,
                email_verified,
                created_at
            FROM users
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]
def update_user(user_id,name,role):
    allowed_roles = {"Student","Teacher","Admin"}

    name = name.strip()

    if len(name) < 2 or len(name) > 100:
        return False, "Name Must Contain 2-100 Characters."

    if role not in allowed_roles:
        return False, "Invalid Role"

    with get_db() as conn:

        target = conn.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not target:
            return False, "User Not Found."

        if role != "Admin":
            admin_count = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'Admin' " 
            ).fetchone()[0]

            current_role = conn.execute(
                "SELECT role FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()["role"]

            if current_role == "Admin" and admin_count <=1:
                return False, "Cannot remove the last Admin."
            
        conn.execute(
            """
            UPDATE users
            SET name = ?, role = ?
            WHERE id = ?
            """,
            (name, role, user_id)
        )

    return True, "User updated successfully."


def delete_user(user_id, current_admin_id):
    if user_id == current_admin_id:
        return False, "You cannot delete your own account."

    with get_db() as conn:

        target = conn.execute(
            "SELECT id, role FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not target:
            return False, "User not found."

        if target["role"] == "Admin":
            admin_count = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'Admin'"
            ).fetchone()[0]

            if admin_count <= 1:
                return False, "Cannot delete the last Admin."

        conn.execute(
            "DELETE FROM users WHERE id = ?",
            (user_id,)
        )

    return True, "User deleted successfully."

def save_quiz_history(user_id, topic, difficulty, total_questions, score, quiz_data):
    import json

    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO quizzes (
                user_id,
                topic,
                difficulty,
                total_questions,
                score,
                quiz_data
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                topic,
                difficulty,
                total_questions,
                score,
                json.dumps(quiz_data)
            )
        )

        return cursor.lastrowid


def get_quiz_history(user_id, limit=20):
    import json

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM quizzes
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit)
        ).fetchall()

        history = []

        for row in rows:
            quiz = dict(row)
            quiz["quiz_data"] = json.loads(quiz["quiz_data"])
            history.append(quiz)

        return history


def clear_quiz_history(user_id):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM quizzes WHERE user_id = ?",
            (user_id,)
        )

        return True

# ==========================================
# CODING ASSISTANT HISTORY
# ==========================================

def save_coding_message(user_id, role, message):

    with get_db() as conn:

        conn.execute(
            """
            INSERT INTO coding_history (
                user_id,
                role,
                message
            )
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                role,
                message
            )
        )


def get_coding_history(user_id, limit=50):

    limit = max(1, min(int(limit), 100))

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT
                role,
                message,
                created_at
            FROM coding_history
            WHERE user_id = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (
                user_id,
                limit
            )
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]


def clear_coding_history(user_id):

    with get_db() as conn:

        conn.execute(
            """
            DELETE FROM coding_history
            WHERE user_id = ?
            """,
            (user_id,)
        )

        return True

# ==========================================
# STUDY PLANNER
# ==========================================

def add_study_task(
    user_id,
    subject,
    topic,
    due_date,
    priority="Medium"
):
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO study_tasks (
                user_id,
                subject,
                topic,
                due_date,
                priority
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                subject,
                topic,
                due_date,
                priority
            )
        )

        return cursor.lastrowid


def get_study_tasks(user_id):
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM study_tasks
            WHERE user_id = ?
            ORDER BY
                CASE status
                    WHEN 'Pending' THEN 0
                    ELSE 1
                END,
                due_date ASC,
                id DESC
            """,
            (user_id,)
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]


def update_study_task(
    task_id,
    user_id,
    subject,
    topic,
    due_date,
    priority,
    status
):
    with get_db() as conn:
        cursor = conn.execute(
            """
            UPDATE study_tasks
            SET
                subject = ?,
                topic = ?,
                due_date = ?,
                priority = ?,
                status = ?
            WHERE id = ?
            AND user_id = ?
            """,
            (
                subject,
                topic,
                due_date,
                priority,
                status,
                task_id,
                user_id
            )
        )

        return cursor.rowcount > 0


def delete_study_task(task_id, user_id):
    with get_db() as conn:
        cursor = conn.execute(
            """
            DELETE FROM study_tasks
            WHERE id = ?
            AND user_id = ?
            """,
            (
                task_id,
                user_id
            )
        )

        return cursor.rowcount > 0
    
def save_research_message(user_id, role, topic, message):
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO research_history (
                user_id, role, topic, message
            )
            VALUES (?, ?, ?, ?)
            """,
            (user_id, role, topic, message)
        )
        return cursor.lastrowid


def get_research_history(user_id, limit=50):
    limit = max(1, min(int(limit), 100))

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT id, role, topic, message, created_at
            FROM research_history
            WHERE user_id = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (user_id, limit)
        ).fetchall()

        return [dict(row) for row in rows]


def clear_research_history(user_id):
    with get_db() as conn:
        cursor = conn.execute(
            """
            DELETE FROM research_history
            WHERE user_id = ?
            """,
            (user_id,)
        )
        return cursor.rowcount

# ==========================================
# CAREER GUIDANCE HISTORY
# ==========================================

def save_career_guidance(
    user_id,
    interests,
    skills,
    education_level,
    career_result
):
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO career_history (
                user_id,
                interests,
                skills,
                education_level,
                career_result
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                interests,
                skills,
                education_level,
                career_result
            )
        )

        return cursor.lastrowid


def get_career_history(user_id, limit=20):
    limit = max(1, min(int(limit), 50))

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                interests,
                skills,
                education_level,
                career_result,
                created_at
            FROM career_history
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit)
        ).fetchall()

        return [dict(row) for row in rows]


def clear_career_history(user_id):
    with get_db() as conn:
        cursor = conn.execute(
            """
            DELETE FROM career_history
            WHERE user_id = ?
            """,
            (user_id,)
        )

        return cursor.rowcount


if __name__ == "__main__":
    init_db()

    print("StudyMate_GPT database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")
from datetime import datetime, timedelta, timezone
import secrets
import bcrypt
from config import OTP_EXPIRY_MINUTES, OTP_MAX_ATTEMPTS
from database.db import get_db

PUBLIC_ROLES = {"Student", "Teacher"}
def normalize_email(email: str) -> str:
    return email.strip().lower()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False

def validate_password(password: str):
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    if not any(c.isupper() for c in password):
        return False, "Password must contain an uppercase letter."
    if not any(c.islower() for c in password):
        return False, "Password must contain a lowercase letter."
    if not any(c.isdigit() for c in password):
        return False, "Password must contain a number."
    return True, ""

def create_otp(email: str):
    email = normalize_email(email)
    otp = f"{secrets.randbelow(1_000_000):06d}"
    otp_hash = bcrypt.hashpw(otp.encode(), bcrypt.gensalt()).decode()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=OTP_EXPIRY_MINUTES)

    with get_db() as conn:
        conn.execute(
            "UPDATE otp_codes SET verified=1 WHERE email=? AND verified=0",
            (email,)
        )
        conn.execute(
            """INSERT INTO otp_codes
               (email, otp_hash, expires_at, attempts, verified)
               VALUES (?, ?, ?, 0, 0)""",
            (email, otp_hash, expires_at.isoformat())
        )
    return otp

def verify_otp(email: str, otp: str):
    email = normalize_email(email)

    with get_db() as conn:
        row = conn.execute(
            """SELECT * FROM otp_codes
               WHERE email=? AND verified=0
               ORDER BY id DESC LIMIT 1""",
            (email,)
        ).fetchone()

        if not row:
            return False, "No active OTP found."

        if row["attempts"] >= OTP_MAX_ATTEMPTS:
            return False, "Too many OTP attempts. Request a new OTP."

        expires_at = datetime.fromisoformat(row["expires_at"])
        if datetime.now(timezone.utc) > expires_at:
            return False, "OTP expired. Request a new OTP."

        conn.execute(
            "UPDATE otp_codes SET attempts=attempts+1 WHERE id=?",
            (row["id"],)
        )

        if not bcrypt.checkpw(otp.encode(), row["otp_hash"].encode()):
            return False, "Invalid OTP."

        conn.execute(
            "UPDATE otp_codes SET verified=1 WHERE id=?",
            (row["id"],)
        )
        return True, "OTP verified."

def create_user(name, email, password, role):
    email = normalize_email(email)

    if role not in PUBLIC_ROLES:
        return False, "Invalid role."

    ok, message = validate_password(password)
    if not ok:
        return False, message

    with get_db() as conn:
        verified = conn.execute(
            """SELECT id FROM otp_codes
               WHERE email=? AND verified=1
               ORDER BY id DESC LIMIT 1""",
            (email,)
        ).fetchone()

        if not verified:
            return False, "Email must be OTP verified first."

        try:
            conn.execute(
                """INSERT INTO users
                   (name, email, password_hash, role, email_verified)
                   VALUES (?, ?, ?, ?, 1)""",
                (name.strip(), email, hash_password(password), role)
            )
            return True, "Registration successful."
        except Exception:
            return False, "Unable to create account. The email may already exist."

def authenticate(email, password):
    email = normalize_email(email)
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash, role FROM users WHERE email=?",
            (email,)
        ).fetchone()

    if not row or not verify_password(password, row["password_hash"]):
        return None

    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
    }

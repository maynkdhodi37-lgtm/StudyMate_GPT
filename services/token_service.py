
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from config import SESSION_SECRET_KEY


TOKEN_EXPIRY_SECONDS = 8 * 60 * 60
TOKEN_SALT = "studymate-auth"


if not SESSION_SECRET_KEY:
    raise RuntimeError("SESSION_SECRET_KEY is not configured.")


serializer = URLSafeTimedSerializer(
    secret_key=SESSION_SECRET_KEY,
    salt=TOKEN_SALT,
)


def create_access_token(user_id: int) -> str:
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("Invalid user ID.")

    return serializer.dumps({"user_id": user_id})


def verify_access_token(token: str):
    try:
        data = serializer.loads(
            token,
            max_age=TOKEN_EXPIRY_SECONDS,
        )

        user_id = data.get("user_id")

        if not isinstance(user_id, int) or user_id <= 0:
            return None

        return user_id

    except (BadSignature, SignatureExpired):
        return None

from collections import defaultdict
from time import time
from fastapi import FastAPI, HTTPException, Request,Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from typing import Literal
from datetime import date

from config import ALLOWED_ORIGINS
from database.db import (init_db,get_db,get_admin_dashboard_stats,
                        get_all_users,update_user,delete_user,
                        get_dashboard_stats,get_recent_activity,
                        save_chat_message,get_chat_history,
                        clear_chat_history,add_activity,
                        save_coding_message,get_coding_history,
                        clear_coding_history,add_study_task,
                        get_study_tasks,update_study_task,delete_study_task,
                        save_research_message,get_research_history,clear_research_history,
                        save_career_guidance,get_career_history,clear_career_history)
from services.auth_service import create_otp, verify_otp, create_user, authenticate
from services.email_service import send_otp_email
from services.token_service import create_access_token,verify_access_token


app = FastAPI(title="StudyMate_GPT Auth API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET","POST","PUT","DELETE","OPTIONS"],
    allow_headers=["Content-Type"],
)

# Simple development rate limiter.
# For production at scale, replace with Redis/API gateway rate limiting.
rate_log = defaultdict(list)

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    user_id = verify_access_token(credentials.credentials)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token."
        )

    with get_db() as conn:
        user = conn.execute(
            """
            SELECT id, name, email, role, email_verified, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account not found."
        )

    return dict(user)

def require_admin(current_user:dict = Depends(get_current_user)):
    if current_user["role"] != "Admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required.")
    
    return current_user

def check_rate_limit(key: str, limit=5, window=300):
    now = time()
    rate_log[key] = [t for t in rate_log[key] if now - t < window]
    if len(rate_log[key]) >= limit:
        return False
    rate_log[key].append(now)
    return True

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role:Literal["Student","Teacher"] = "Student"

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class ChatMessageRequest(BaseModel):
    role: Literal["user", "assistant"]
    message: str = Field(min_length=1, max_length=10000)

class ResearchMessageRequest(BaseModel):
    role: Literal["user", "assistant"]
    topic: str = Field(min_length=2, max_length=200)
    message: str = Field(min_length=1, max_length=10000)

class CareerGuidanceRequest(BaseModel):
    interests: str = Field(min_length=2, max_length=1000)
    skills: str = Field(min_length=2, max_length=1000)
    education_level: str = Field(min_length=2, max_length=100)
    career_result: str = Field(min_length=1, max_length=20000)

class ChatActivityRequest(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    details: str = Field(
        default="AI Study Chat interaction",
        max_length=200
    )

class UpdateUserRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    role: Literal["Student", "Teacher", "Admin"]

class StudyTaskRequest(BaseModel):
    subject: str = Field(min_length=2, max_length=100)
    topic: str = Field(min_length=2, max_length=200)
    due_date: str = Field(min_length=10, max_length=10)
    priority: Literal["Low", "Medium", "High"] = "Medium"


class UpdateStudyTaskRequest(StudyTaskRequest):
    status: Literal["Pending", "Completed"] = "Pending"

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "service": "StudyMate_GPT"}

@app.post("/auth/send-otp")
def send_otp(payload: OTPRequest, request: Request):
    key = f"{request.client.host}:{payload.email.lower()}"
    if not check_rate_limit(key):
        raise HTTPException(status_code=429, detail="Too many requests. Try again later.")

    try:
        otp = create_otp(payload.email)
        send_otp_email(payload.email, otp)
        return {"message": "OTP sent successfully."}
    except Exception:
        # Do not expose SMTP/database details to the client.
        raise HTTPException(status_code=500, detail="Unable to send OTP.")

# STUDY PLANNER API
@app.get("/planner/tasks")
def planner_get_tasks(
    current_user: dict = Depends(get_current_user)
):
    tasks = get_study_tasks(current_user["id"])

    return {
        "success": True,
        "tasks": tasks
    }


@app.post("/planner/tasks")
def planner_add_task(
    payload: StudyTaskRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        due_date = date.fromisoformat(payload.due_date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid due date. Use YYYY-MM-DD format."
        )

    task_id = add_study_task(
        current_user["id"],
        payload.subject.strip(),
        payload.topic.strip(),
        due_date.isoformat(),
        payload.priority
    )

    add_activity(
        current_user["id"],
        "Study Planner",
        "New study task added",
        payload.subject.strip()
    )

    return {
        "success": True,
        "message": "Study task added successfully.",
        "task_id": task_id
    }


@app.put("/planner/tasks/{task_id}")
def planner_update_task(
    task_id: int,
    payload: UpdateStudyTaskRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        due_date = date.fromisoformat(payload.due_date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid due date. Use YYYY-MM-DD format."
        )

    updated = update_study_task(
        task_id,
        current_user["id"],
        payload.subject.strip(),
        payload.topic.strip(),
        due_date.isoformat(),
        payload.priority,
        payload.status
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Study task not found."
        )

    return {
        "success": True,
        "message": "Study task updated successfully."
    }


@app.delete("/planner/tasks/{task_id}")
def planner_delete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user)
):
    deleted = delete_study_task(
        task_id,
        current_user["id"]
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Study task not found."
        )

    return {
        "success": True,
        "message": "Study task deleted successfully."
    }

@app.post("/auth/verify-otp")
def verify(payload: OTPVerifyRequest):
    ok, message = verify_otp(payload.email, payload.otp)
    if not ok:
        raise HTTPException(status_code=400, detail=message)
    return {"message": message}

@app.post("/auth/register")
def register(payload: RegisterRequest):
    ok, message = create_user(
        payload.name,
        payload.email,
        payload.password,
        payload.role
    )
    if not ok:
        raise HTTPException(status_code=400, detail=message)
    return {"message": message}

@app.post("/auth/login")
def login(payload: LoginRequest):
    user = authenticate(payload.email, payload.password)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    access_token = create_access_token(user["id"])

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }
@app.get("/auth/me")
def get_my_account(
    current_user: dict = Depends(get_current_user)
):
    return {"user": current_user}

@app.get("/admin/stats")
def admin_stats(admin: dict = Depends(require_admin)):
    stats = get_admin_dashboard_stats()

    return {
        "message" : "Admin Statistics Fetched Successfully.",
        "stats" : stats
    }

@app.get("/admin/users")
def admin_users(admin: dict = Depends(require_admin)):
    users = get_all_users()

    return {
        "message" : "Users Fetched Successfully.",
        "total_users" : len(users),
        "users" : users
    }

@app.put("/admin/users/{user_id}")
def admin_update_user(
    user_id: int,
    payload: UpdateUserRequest,
    admin: dict = Depends(require_admin)
):
    success, message = update_user(
        user_id,
        payload.name,
        payload.role
    )

    if not success:
        raise HTTPException(
            status_code=400,
            detail=message
        )

    return {
        "message": message
    }
@app.delete("/admin/users/{user_id}")
def admin_delete_user(
    user_id : int,
    admin:dict = Depends(require_admin)):

    success,message = delete_user(user_id,admin["id"])

    if not success:
        raise HTTPException(status_code=400,detail=message)

    return {
        "message" : message
    }

@app.get("/dashboard/stats")
def dashboard_stats(current_user : dict = Depends(get_current_user)):
    if current_user["role"] not in ["Student","Teacher"]:
        raise HTTPException(
            status_code = 403,
            detail = "Student dashboard access reqired."
        )

    stats = get_dashboard_stats(current_user["id"])

    return {
        "message" : "Dashboard statistics fetched successfully.",
        "stats" : stats
    }

@app.get("/dashboard/activity")
def dashboard_activity(current_user:dict = Depends(get_current_user)):
    if current_user["role"] not in ["Student","Teacher"]:
        raise HTTPException(
            status_code=403,
            detail = "Student dashboard access reqired."        
        )

    activities = get_recent_activity(
        current_user["id"],
        limit=10
    )

    return {
        "message" : "Recent Activity Fetched Successfully",
        "total_activities" : len(activities),
        "activities" : activities
    }

@app.get("/chat/history")
def chat_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Chat access required."
        )

    messages = get_chat_history(
        current_user["id"],
        limit=50
    )

    return {
        "message": "Chat history fetched successfully.",
        "messages": messages
    }
@app.post("/chat/messages")
def create_chat_message(
    payload: ChatMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Chat access required."
        )

    save_chat_message(
        user_id=current_user["id"],
        role=payload.role,
        message=payload.message
    )

    return {
        "message": "Chat message saved successfully."
    }
@app.delete("/chat/history")
def delete_chat_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Chat access required."
        )

    clear_chat_history(current_user["id"])

    return {
        "message": "Chat history cleared successfully."
    }
@app.post("/chat/activity")
def create_chat_activity(
    payload: ChatActivityRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Chat access required."
        )

    add_activity(
        user_id=current_user["id"],
        activity_type="chat",
        title=payload.title,
        details=payload.details
    )

    return {
        "message": "Chat activity recorded successfully."
    }

# ==========================================
# CODING ASSISTANT API
# ==========================================

@app.get("/coding/history")
def coding_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Coding Assistant access required."
        )

    messages = get_coding_history(
        current_user["id"],
        limit=50
    )

    return {
        "message": "Coding history fetched successfully.",
        "history": messages
    }


@app.post("/coding/messages")
def create_coding_message(
    payload: ChatMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Coding Assistant access required."
        )

    save_coding_message(
        user_id=current_user["id"],
        role=payload.role,
        message=payload.message
    )

    return {
        "message": "Coding message saved successfully."
    }


@app.delete("/coding/history")
def delete_coding_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Coding Assistant access required."
        )

    clear_coding_history(current_user["id"])

    return {
        "message": "Coding history cleared successfully."
    }


@app.post("/coding/activity")
def create_coding_activity(
    payload: ChatActivityRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Coding Assistant access required."
        )

    add_activity(
        user_id=current_user["id"],
        activity_type="coding",
        title=payload.title,
        details=payload.details
    )

    return {
        "message": "Coding activity recorded successfully."
    }

# ==========================================
# RESEARCH ASSISTANT API
# ==========================================

@app.get("/research/history")
def research_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Research Assistant access required."
        )

    messages = get_research_history(
        current_user["id"],
        limit=50
    )

    return {
        "success": True,
        "history": messages
    }


@app.post("/research/messages")
def create_research_message(
    payload: ResearchMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Research Assistant access required."
        )

    save_research_message(
        user_id=current_user["id"],
        role=payload.role,
        topic=payload.topic.strip(),
        message=payload.message.strip()
    )

    return {
        "success": True,
        "message": "Research message saved successfully."
    }


@app.delete("/research/history")
def delete_research_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Research Assistant access required."
        )

    clear_research_history(current_user["id"])

    return {
        "success": True,
        "message": "Research history cleared successfully."
    }

@app.post("/research/activity")
def create_research_activity(
    payload: ChatActivityRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Research Assistant access required."
        )

    add_activity(
        user_id=current_user["id"],
        activity_type="research",
        title=payload.title,
        details=payload.details
    )

    return {
        "success": True,
        "message": "Research activity recorded successfully."
    }

# ==========================================
# CAREER GUIDANCE API
# ==========================================

@app.get("/career/history")
def career_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Career Guidance access required."
        )

    history = get_career_history(
        current_user["id"],
        limit=20
    )

    return {
        "success": True,
        "history": history
    }


@app.post("/career/generate")
def create_career_guidance(
    payload: CareerGuidanceRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Career Guidance access required."
        )

    career_id = save_career_guidance(
        user_id=current_user["id"],
        interests=payload.interests.strip(),
        skills=payload.skills.strip(),
        education_level=payload.education_level.strip(),
        career_result=payload.career_result.strip()
    )

    return {
        "success": True,
        "message": "Career guidance saved successfully.",
        "career_id": career_id
    }


@app.delete("/career/history")
def delete_career_history(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Career Guidance access required."
        )

    clear_career_history(current_user["id"])

    return {
        "success": True,
        "message": "Career history cleared successfully."
    }


@app.post("/career/activity")
def create_career_activity(
    payload: ChatActivityRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["Student", "Teacher"]:
        raise HTTPException(
            status_code=403,
            detail="Career Guidance access required."
        )

    add_activity(
        user_id=current_user["id"],
        activity_type="career",
        title=payload.title,
        details=payload.details
    )

    return {
        "success": True,
        "message": "Career activity recorded successfully."
    }

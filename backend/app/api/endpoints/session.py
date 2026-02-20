from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
import asyncio
import os
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

AUTH_FILE = os.getenv("AUTH_FILE", os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'auth.json'))

# Simple in-memory login job state
_login_job = {"status": "idle", "error": None}  # idle | pending | success | failed


class SessionStatus(BaseModel):
    logged_in: bool
    auth_file_exists: bool
    login_job_status: str  # idle | pending | success | failed


class LoginResponse(BaseModel):
    message: str
    status: str


async def _do_login():
    """Background task to run interactive login."""
    global _login_job
    _login_job = {"status": "pending", "error": None}
    try:
        from app.services.browser import browser_manager
        logger.info("Starting interactive login...")
        await browser_manager.login()

        if os.path.exists(AUTH_FILE):
            _login_job = {"status": "success", "error": None}
            logger.info("Login successful!")
        else:
            _login_job = {"status": "failed", "error": "auth.json not created"}
    except Exception as e:
        logger.error(f"Login failed: {e}")
        _login_job = {"status": "failed", "error": str(e)}


@router.get("/session/status", response_model=SessionStatus)
def get_session_status():
    auth_exists = os.path.exists(AUTH_FILE)
    return SessionStatus(
        logged_in=auth_exists,
        auth_file_exists=auth_exists,
        login_job_status=_login_job["status"],
    )


@router.post("/session/login", response_model=LoginResponse)
async def trigger_login(background_tasks: BackgroundTasks):
    global _login_job
    if _login_job["status"] == "pending":
        raise HTTPException(status_code=409, detail="A login process is already running")

    background_tasks.add_task(_do_login)
    _login_job = {"status": "pending", "error": None}
    return LoginResponse(
        message="Login browser window is opening. Please log in with your Google account.",
        status="pending",
    )


@router.delete("/session", response_model=LoginResponse)
def clear_session():
    """Clear auth.json to force re-login."""
    if os.path.exists(AUTH_FILE):
        os.remove(AUTH_FILE)
    _login_job["status"] = "idle"
    return LoginResponse(message="Session cleared.", status="idle")

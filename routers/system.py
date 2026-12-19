"""
System Routes: Health checks, settings, and first-time setup
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pathlib import Path
import re
import asyncio
from core.schemas import ModeToggleRequest, FirstTimeSetupRequest
from core.config import settings
import db_core
import db_utils
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

STATIC_DIR = Path("static")
INDEX_HTML = Path("templates/index.html")
_ASSET_REF = re.compile(r'(/static/[\w.\-]+\.(?:js|css))"')

# CEFR level progression
LEVEL_ORDER = [
    "A1.1", "A1.2", "A2.1", "A2.2",
    "B1.1", "B1.2", "B2.1", "B2.2"
]


def get_dev_mode() -> bool:
    """Check if dev mode is enabled."""
    return db_core.get_app_setting("dev_mode", "false") == "true"


def asset_version() -> str:
    """Fingerprint of the frontend bundle, used to bust browser caches.

    A browser that keeps an old ``app.js`` runs old JavaScript against a new
    server contract (that is how a fixed slow-mode stayed silent). Giving every
    asset a ``?v=`` that changes when any file changes means a normal refresh
    always lands on the current build.
    """
    newest = 0.0
    for path in STATIC_DIR.glob("*"):
        if path.suffix in {".js", ".css"}:
            newest = max(newest, path.stat().st_mtime)
    return str(int(newest))


@router.get("/")
async def root():
    """Serve the shell with versioned asset URLs (revalidated, never stale)."""
    html = INDEX_HTML.read_text(encoding="utf-8")
    version = asset_version()
    html = _ASSET_REF.sub(lambda match: f'{match.group(1)}?v={version}"', html)
    # The build stamp makes "which JavaScript am I running?" answerable from the
    # page itself instead of guesswork about browser caches.
    html = html.replace("__BUILD__", version)
    return HTMLResponse(html, headers={"Cache-Control": "no-cache"})


@router.get("/api/health")
async def health_check():
    """Check API and database health."""
    from services import llm, progress_sync

    return {
        "status": "ok",
        "database": "connected",
        # the LLM key lives in data/api.txt; the value is never echoed here
        "llm_configured": llm.is_configured(),
        "llm_model": settings.LLM_MODEL if llm.is_configured() else None,
        "progress_sync": progress_sync.status(),
        "message": "API running"
    }


@router.get("/api/mode")
async def get_app_mode():
    """Get current application mode and user setup state."""
    dev_mode = get_dev_mode()
    starting_level = db_core.get_app_setting("starting_level")
    current_level = db_core.get_app_setting("current_level")
    homework_blocking = db_core.get_app_setting("homework_blocking_enabled", "true") == "true"
    return {
        "mode": "dev" if dev_mode else "production",
        "starting_level": starting_level,
        "current_level": current_level,
        "homework_blocking_enabled": homework_blocking
    }


@router.post("/api/mode/toggle")
async def toggle_app_mode(request: ModeToggleRequest):
    """Toggle development mode on or off."""
    db_core.set_app_setting("dev_mode", "true" if request.dev_mode else "false")
    return {
        "status": "success",
        "mode": "dev" if request.dev_mode else "production"
    }


@router.post("/api/settings/mode")
async def toggle_mode(request: ModeToggleRequest):
    """Toggle development mode (alias for /api/mode/toggle)."""
    return await toggle_app_mode(request)


@router.post("/api/settings/homework-blocking")
async def toggle_homework_blocking(enabled: bool = True):
    """Toggle homework blocking on or off.
    
    Args:
        enabled: True to enable blocking (production mode), False to disable (dev mode)
    
    When disabled, all lessons are accessible regardless of homework completion.
    When enabled, next lesson is blocked until current homework is submitted and passed.
    """
    db_core.set_app_setting("homework_blocking_enabled", "true" if enabled else "false")
    return {
        "status": "success",
        "homework_blocking_enabled": enabled,
        "message": "Homework blocking " + ("enabled" if enabled else "disabled")
    }


@router.get("/api/llm/status")
async def llm_status():
    """Report the LLM configuration without spending a token or leaking the key."""
    from services import llm

    return llm.client_info()


@router.get("/api/curriculum/plan")
async def get_curriculum_plan():
    """Build a readable plan from the v3 curriculum files."""
    from services import curriculum_service

    try:
        plan = await asyncio.to_thread(_render_curriculum_plan, curriculum_service)
    except Exception:
        logger.exception("Could not build the curriculum plan")
        raise HTTPException(status_code=500, detail="Could not load curriculum plan")
    return {"plan": plan}


def _render_curriculum_plan(curriculum_service) -> str:
    """Render the authored week and day summaries for the plain-text plan panel."""
    weeks = curriculum_service.available_weeks()
    if not weeks:
        return "No curriculum weeks are currently available."

    unit = "week" if len(weeks) == 1 else "weeks"
    lines = [f"{len(weeks)} {unit} · five study days per week", ""]
    for week in weeks:
        number = week["week"]
        detail = curriculum_service.week_detail(number)
        level = week.get("syllabus_level") or week.get("target_proficiency")
        heading = f"Week {number} — {week.get('title') or 'Untitled'}"
        lines.append(f"{heading} · {level}" if level else heading)
        for day in detail.get("days_detail", []):
            title = day.get("title") or "Untitled lesson"
            line = f"  Day {day['day']} — {title}"
            if day.get("grammar_topic"):
                line += f" · {day['grammar_topic']}"
            if day.get("can_do"):
                line += f" ({day['can_do']})"
            lines.append(line)
        lines.append("")
    return "\n".join(lines).rstrip()


@router.post("/api/setup/first-time")
async def first_time_setup(request: FirstTimeSetupRequest):
    """Initial user setup with starting level selection."""
    try:
        if request.starting_level not in LEVEL_ORDER:
            raise HTTPException(status_code=400, detail="Invalid starting level")
        
        db_core.set_app_setting("starting_level", request.starting_level)
        db_core.set_app_setting("current_level", request.starting_level)
        db_core.set_app_setting("setup_completed", "true")
        
        # Initialize student profile
        db_utils.update_student_level(1, request.starting_level)
        
        return {
            "status": "success",
            "starting_level": request.starting_level,
            "current_level": db_core.get_app_setting("current_level")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

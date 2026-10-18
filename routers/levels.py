"""Level routes: the level screen, starting a level and the level exam gate.

* ``GET  /api/levels``                 - every level with status, progress and exam state
* ``GET  /api/levels/{code}/days``     - completion state of each lesson day of a level
* ``POST /api/levels/{code}/start``    - make an open level the active one
* ``GET  /api/levels/{code}/exam``     - the level exam (gated, see below)

Errors carry a machine-readable ``detail.code``:

* ``level_locked``    (403) - an earlier, fully written level exam is not passed (``required``)
* ``days_incomplete`` (403) - the exam opens only when every lesson day is complete
* ``exam_unavailable``(404) - the level exam is not authored yet

Day, week and exam endpoints of the curriculum use ``guard_day`` / ``guard_week``
so the lock holds on the server, not only in the UI.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, NoReturn

from fastapi import APIRouter, HTTPException

import db_levels
from services import levels

router = APIRouter()
logger = logging.getLogger(__name__)


def _raise(exc: levels.LevelError) -> NoReturn:
    if isinstance(exc, levels.LevelLocked):
        raise HTTPException(
            status_code=403,
            detail={"code": "level_locked", "level": exc.level, "required": exc.required,
                    "message": f"Pass the {exc.required} level exam first."},
        ) from exc
    if isinstance(exc, levels.DaysIncomplete):
        raise HTTPException(
            status_code=403,
            detail={"code": "days_incomplete", "remaining": exc.remaining, "total": exc.total,
                    "message": f"{exc.remaining} of {exc.total} lesson days are still open."},
        ) from exc
    if isinstance(exc, levels.ExamUnavailable):
        raise HTTPException(
            status_code=404,
            detail={"code": "exam_unavailable", "message": "This level exam is not available yet."},
        ) from exc
    raise HTTPException(status_code=404, detail={"code": "unknown_level", "message": str(exc)}) from exc


def guard_day(day: int, user_id: int = 1) -> None:
    """403 ``level_locked`` for a lesson day behind an unpassed level exam."""
    try:
        levels.require_day_allowed(day, user_id)
    except levels.LevelError as exc:
        _raise(exc)


def guard_week(week: int, user_id: int = 1) -> None:
    try:
        levels.require_week_allowed(week, user_id)
    except levels.LevelError as exc:
        _raise(exc)


@router.get("/api/levels")
async def list_levels(user_id: int = 1) -> Dict[str, Any]:
    return levels.overview(user_id)


@router.get("/api/levels/{code}/days")
async def level_days(code: str, user_id: int = 1) -> Dict[str, Any]:
    try:
        level = levels.get_level(code)
        passed = db_levels.get_all(user_id)
        blocker = levels.blocking_level(level.code, passed)
    except levels.LevelError as exc:
        _raise(exc)
    if blocker:
        _raise(levels.LevelLocked(level.code, blocker))
    snap = levels.Snapshot.load(user_id)
    return {
        "code": level.code,
        "days": levels.level_days(level, snap),
        "progress": levels.level_progress(level, snap),
    }


@router.post("/api/levels/{code}/start")
async def start_level(code: str, user_id: int = 1) -> Dict[str, Any]:
    """Make an open level the active one (the screen's Start / Continue button)."""
    try:
        level = levels.get_level(code)
        blocker = levels.blocking_level(level.code, db_levels.get_all(user_id))
    except levels.LevelError as exc:
        _raise(exc)
    if blocker:
        _raise(levels.LevelLocked(level.code, blocker))
    levels.set_current_level(level.code)
    return {"success": True, "current_level": level.code}


@router.get("/api/levels/{code}/exam")
async def level_exam(code: str, user_id: int = 1) -> Dict[str, Any]:
    """The level exam. Opens only when every lesson day of the level is complete."""
    try:
        level = levels.exam_gate(code, user_id)
    except levels.LevelError as exc:
        _raise(exc)
    # The exam content comes with the item pipeline (plan phase 5.6).
    return {"code": level.code, "exam": level.exam, "available": True}

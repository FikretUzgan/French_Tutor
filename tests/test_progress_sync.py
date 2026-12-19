"""Progress sync: dump, commit and push the learner's progress (design 2026-12-19)."""

from __future__ import annotations

from services import progress_sync


def test_status_is_disabled_without_a_clone():
    status = progress_sync.status()
    assert status["enabled"] is False and status["state"] == "disabled"


def test_calls_do_nothing_without_a_clone():
    progress_sync.day_touched(1)
    progress_sync.block_exam_done(20, 40.0, 100.0)
    progress_sync.level_exam_done("A1.1", True, 78.0, 100.0)
    assert progress_sync.wait_idle(1)
    assert progress_sync._jobs.unfinished_tasks == 0

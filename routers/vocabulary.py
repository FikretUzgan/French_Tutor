"""
Vocabulary Routes: practice and statistics over the learner's SRS cards
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import db_srs
from services import vocab_practice
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class VocabularyCheckRequest(BaseModel):
    """Request model for vocabulary check (``question_id`` is the card id, e.g. v0701)."""
    question_id: str
    user_answer: str
    mode: str = "daily"
    user_id: Optional[int] = 1


@router.get("/api/vocabulary")
async def list_vocabulary(user_id: int = 1):
    """List the words in the learner's deck (days with attempts become cards)."""
    try:
        db_srs.sync_studied_days(user_id=user_id)
        words = [
            item for item in
            (vocab_practice.enrich(card) for card in db_srs.get_srs_items(user_id=user_id, kind=db_srs.KIND_WORD))
            if item
        ]
        return {
            "user_id": user_id,
            "total_learned": len(words),
            "words": words
        }
    except Exception as e:
        logger.error(f"Failed to get vocabulary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/vocabulary/practice")
async def get_vocabulary_practice(mode: str = "daily", limit: int = 10, user_id: int = 1):
    """Practice questions: daily (due + new), weak (missed words) or all."""
    try:
        session = vocab_practice.practice_questions(mode=mode, limit=limit, user_id=user_id)
        return {
            "user_id": user_id,
            **session,
            "message": f"{session['count']} vocabulary questions ready for {session['mode']} practice"
        }
    except Exception as e:
        logger.error(f"Failed to get vocabulary practice: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/vocabulary/check")
async def check_vocabulary(request: VocabularyCheckRequest):
    """Grade one answer on the server; daily mode also reschedules the card."""
    try:
        return vocab_practice.check(
            request.question_id,
            request.user_answer,
            mode=request.mode,
            user_id=request.user_id,
        )
    except vocab_practice.UnknownCard:
        raise HTTPException(status_code=404, detail="Vocabulary card not found")
    except Exception as e:
        logger.error(f"Failed to check vocabulary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/vocabulary/stats")
async def get_vocabulary_stats(user_id: int = 1):
    """Vocabulary dashboard numbers for the learner."""
    try:
        return vocab_practice.vocabulary_stats(user_id=user_id)
    except Exception as e:
        logger.error(f"Failed to get vocabulary stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/vocabulary/trending")
async def get_trending_vocabulary(user_id: int = 1, limit: int = 10):
    """The words the learner misses most."""
    try:
        db_srs.sync_studied_days(user_id=user_id)
        words = [
            item for item in
            (vocab_practice.enrich(card) for card in db_srs.get_weak_cards(user_id=user_id, limit=limit, kind=db_srs.KIND_WORD))
            if item
        ]
        return {
            "user_id": user_id,
            "words": words,
            "total": len(words),
            "message": "Your most challenging vocabulary words"
        }
    except Exception as e:
        logger.error(f"Failed to get trending vocabulary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

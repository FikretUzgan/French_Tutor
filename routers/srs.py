"""
SRS Routes: Spaced Repetition System (SM-2 algorithm) over the vocabulary cards
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import db_srs
from services import vocab_practice
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class SRSReviewRequest(BaseModel):
    """Request model for SRS review submission."""
    srs_id: int
    quality: int = Field(ge=0, le=5)  # 0-5: quality of response
    user_id: Optional[int] = 1


def _with_words(cards):
    """Attach the curriculum entry (word, translations) to each card."""
    return [item for item in (vocab_practice.enrich(card) for card in cards) if item]


@router.get("/api/srs/due")
async def get_srs_due(user_id: int = 1, limit: int = 50):
    """Get vocabulary items due for review (SM-2 spaced repetition)."""
    try:
        db_srs.sync_studied_days(user_id=user_id)
        items = _with_words(db_srs.get_srs_due(user_id=user_id, limit=limit))
        return {
            "user_id": user_id,
            "items_due": len(items),
            "items": items,
            "message": f"{len(items)} items due for review"
        }
    except Exception as e:
        logger.error(f"Failed to get SRS items: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/srs/items")
async def get_srs_items(user_id: int = 1, limit: Optional[int] = None):
    """Get all SRS cards with their word and schedule."""
    try:
        db_srs.sync_studied_days(user_id=user_id)
        items = _with_words(db_srs.get_srs_items(user_id=user_id, limit=limit))
        return {
            "user_id": user_id,
            "items": items,
            "items_count": len(items)
        }
    except Exception as e:
        logger.error(f"Failed to get SRS items: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/srs/review")
async def submit_srs_review(request: SRSReviewRequest):
    """Submit a review response for an SRS item and update using SM-2 algorithm."""
    try:
        updated_item = db_srs.review_card(
            request.srs_id, request.quality, user_id=request.user_id
        )
        if updated_item is None:
            raise HTTPException(status_code=404, detail="SRS item not found")

        return {
            "success": True,
            "srs_id": request.srs_id,
            "quality": request.quality,
            "next_review_date": updated_item["next_review_date"],
            "interval": updated_item["interval_days"],
            "ease_factor": updated_item["ease_factor"],
            "updated_item": updated_item,
            "message": "SRS item updated successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to submit SRS review: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/srs/stats")
async def get_srs_stats(user_id: int = 1):
    """Get SRS statistics for a user."""
    try:
        db_srs.sync_studied_days(user_id=user_id)
        return db_srs.get_srs_stats(user_id=user_id)
    except Exception as e:
        logger.error(f"Failed to get SRS stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

"""Grammar practice API."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services import grammar_practice

router = APIRouter()


class GrammarCheckRequest(BaseModel):
    question_id: str
    user_answer: str
    user_id: int = 1


class GrammarPracticeRequest(BaseModel):
    limit: int = 10
    user_id: int = 1


@router.get("/api/grammar/scope")
def get_grammar_scope(user_id: int = 1):
    return grammar_practice.scope(user_id=user_id)


@router.post("/api/grammar/practice")
def create_grammar_practice(request: GrammarPracticeRequest):
    try:
        return grammar_practice.questions(user_id=request.user_id, limit=request.limit)
    except grammar_practice.GenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/api/grammar/check")
def check_grammar(request: GrammarCheckRequest):
    try:
        return grammar_practice.check(request.question_id, request.user_answer, request.user_id)
    except grammar_practice.UnknownQuestion:
        raise HTTPException(status_code=404, detail="Grammar question is not available for this learner")
    except grammar_practice.GenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

"""Multimodal RAG endpoints."""

from __future__ import annotations

from functools import lru_cache

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from multimodalrag.multimodal.engine import MultimodalEngine
from multimodalrag.multimodal.evaluation import evaluate, sample_engine


@lru_cache(maxsize=1)
def engine() -> MultimodalEngine:
    return sample_engine()


class AskIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=3, max_length=1_000)


class AskOut(BaseModel):
    answer: str
    citations: list[str]
    modality: str
    refused: bool


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1/multimodal")

    @router.post("/ask", response_model=AskOut)
    def ask(body: AskIn) -> AskOut:
        a = engine().answer(body.question)
        return AskOut(
            answer=a.text, citations=list(a.citations), modality=a.modality, refused=a.refused
        )

    @router.get("/evaluation")
    def evaluation() -> dict[str, float]:
        return evaluate(engine())

    return router

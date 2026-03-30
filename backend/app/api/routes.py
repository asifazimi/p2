from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..models.model_loader import DEFAULT_MODEL_KEY, ModelKey
from ..services.summarization_service import summarize

router = APIRouter()


@router.get("/health")
async def health():
  return {"status": "ok"}


class SummarizeRequest(BaseModel):
  text: str = Field(..., min_length=1)
  mode: Literal["extractive", "abstractive"] = "abstractive"
  model: ModelKey = DEFAULT_MODEL_KEY
  length: Literal["short", "medium", "long"] = "medium"
  top_k: int | None = Field(default=None, ge=1, le=20)


class ExtractiveSegment(BaseModel):
  text: str
  selected: bool


class SummarizeResponse(BaseModel):
  summary: str
  segments: list[ExtractiveSegment] | None = None


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_text(payload: SummarizeRequest):
  try:
    result = summarize(
      payload.text,
      mode=payload.mode,
      model_key=payload.model,
      length=payload.length,
      top_k=payload.top_k,
    )
    seg_models = (
      [ExtractiveSegment(**s) for s in result.segments]
      if result.segments
      else None
    )
    return SummarizeResponse(summary=result.summary, segments=seg_models)
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(status_code=500, detail="Failed to summarize text.") from exc


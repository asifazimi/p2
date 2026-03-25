from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..services.summarization_service import summarize

router = APIRouter()


@router.get("/health")
async def health():
  return {"status": "ok"}


class SummarizeRequest(BaseModel):
  text: str = Field(..., min_length=1)


class SummarizeResponse(BaseModel):
  summary: str


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_text(payload: SummarizeRequest):
  try:
    summary = summarize(payload.text)
    return SummarizeResponse(summary=summary)
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(status_code=500, detail="Failed to summarize text.") from exc


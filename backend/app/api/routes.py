from typing import Literal

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from ..models.model_loader import DEFAULT_MODEL_KEY, ModelKey
from ..services.pdf_text_extractor import extract_text_from_pdf
from ..services.summarization_service import (
  SegmentInput,
  adjust_summary_difficulty,
  summarize,
)
from ..services.url_text_extractor import extract_text_from_url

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
  difficulty: Literal["beginner", "intermediate", "academic"] = "intermediate"


class ExtractiveSegment(BaseModel):
  text: str
  selected: bool


class GlossaryTermModel(BaseModel):
  term: str
  definition: str


class SummarizeResponse(BaseModel):
  summary: str
  base_summary: str
  difficulty: Literal["beginner", "intermediate", "academic"]
  glossary: list[GlossaryTermModel] = []
  segments: list[ExtractiveSegment] | None = None


class AdjustDifficultyRequest(BaseModel):
  base_summary: str = Field(..., min_length=1)
  source_text: str = Field(..., min_length=1)
  difficulty: Literal["beginner", "intermediate", "academic"] = "intermediate"
  segments: list[ExtractiveSegment] | None = None


class UploadResponse(BaseModel):
  text: str


class UrlExtractRequest(BaseModel):
  url: str = Field(..., min_length=1)


class UrlExtractResponse(BaseModel):
  text: str
  truncated: bool = False
  warning: str | None = None


class RougeEvaluationRequest(BaseModel):
  summary: str = Field(..., min_length=1)
  reference: str = Field(..., min_length=1)


class RougeEvaluationResponse(BaseModel):
  rouge_1: float
  rouge_2: float
  rouge_l: float


class BertScoreEvaluationResponse(BaseModel):
  precision: float
  recall: float
  f1: float


class EvaluationResponse(BaseModel):
  rouge: RougeEvaluationResponse
  bertscore: BertScoreEvaluationResponse


class CoherenceEvaluationRequest(BaseModel):
  summary: str = Field(..., min_length=1)


class CoherenceEvaluationResponse(BaseModel):
  score: float
  sentence_count: int
  label: str


def _segments_for_service(
  segments: list[ExtractiveSegment] | None,
) -> list[SegmentInput] | None:
  if not segments:
    return None
  return [
    {"text": segment.text, "selected": segment.selected}
    for segment in segments
  ]


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_text(payload: SummarizeRequest):
  try:
    result = summarize(
      payload.text,
      mode=payload.mode,
      model_key=payload.model,
      length=payload.length,
      top_k=payload.top_k,
      difficulty=payload.difficulty,
    )
    seg_models = (
      [ExtractiveSegment(**s) for s in result.segments]
      if result.segments
      else None
    )
    return SummarizeResponse(
      summary=result.summary,
      base_summary=result.base_summary,
      difficulty=result.difficulty,
      glossary=[GlossaryTermModel(term=g.term, definition=g.definition) for g in result.glossary],
      segments=seg_models,
    )
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(status_code=500, detail="Failed to summarize text.") from exc


@router.post("/adjust-difficulty", response_model=SummarizeResponse)
async def adjust_difficulty(payload: AdjustDifficultyRequest):
  try:
    result = adjust_summary_difficulty(
      base_summary=payload.base_summary,
      source_text=payload.source_text,
      difficulty=payload.difficulty,
      segments=_segments_for_service(payload.segments),
    )
    seg_models = (
      [ExtractiveSegment(**s) for s in result.segments]
      if result.segments
      else None
    )
    return SummarizeResponse(
      summary=result.summary,
      base_summary=result.base_summary,
      difficulty=result.difficulty,
      glossary=[GlossaryTermModel(term=g.term, definition=g.definition) for g in result.glossary],
      segments=seg_models,
    )
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(
      status_code=500, detail="Failed to adjust summary difficulty."
    ) from exc


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
  allowed_content_types = {"application/pdf", "application/x-pdf"}
  has_pdf_mime_type = file.content_type in allowed_content_types
  has_pdf_extension = (file.filename or "").lower().endswith(".pdf")

  if not has_pdf_mime_type and not has_pdf_extension:
    raise HTTPException(status_code=400, detail="Only PDF files are supported.")

  try:
    pdf_bytes = await file.read()
    extracted_text = extract_text_from_pdf(pdf_bytes)
    return UploadResponse(text=extracted_text)
  except ModuleNotFoundError as exc:
    raise HTTPException(
      status_code=500,
      detail="PDF extraction dependency missing. Install backend requirements first.",
    ) from exc
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(status_code=500, detail="Failed to extract PDF text.") from exc


@router.post("/extract-url", response_model=UrlExtractResponse)
async def extract_url(payload: UrlExtractRequest):
  try:
    extracted_text, truncated, used_fallback = extract_text_from_url(payload.url)
    warning = None
    if truncated:
      warning = "Article is very long. Input text was truncated for processing."
    elif used_fallback:
      warning = "Used fallback extraction. Please review extracted text before summarizing."
    return UrlExtractResponse(
      text=extracted_text,
      truncated=truncated,
      warning=warning,
    )
  except (ModuleNotFoundError, ImportError) as exc:
    raise HTTPException(
      status_code=500,
      detail=(
        "URL extraction dependency missing. Install backend requirements first."
      ),
    ) from exc
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(status_code=500, detail="Failed to extract URL text.") from exc


@router.post("/evaluate/rouge", response_model=RougeEvaluationResponse)
async def evaluate_rouge_scores(payload: RougeEvaluationRequest):
  try:
    from ..evaluation.rouge_eval import evaluate as evaluate_rouge

    scores = evaluate_rouge(summary=payload.summary, reference=payload.reference)
    return RougeEvaluationResponse(**scores)
  except ModuleNotFoundError as exc:
    raise HTTPException(
      status_code=500,
      detail="ROUGE dependency missing. Install backend requirements first.",
    ) from exc
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(
      status_code=500, detail="Failed to evaluate ROUGE scores."
    ) from exc


@router.post("/evaluate/bertscore", response_model=BertScoreEvaluationResponse)
async def evaluate_bertscore_scores(payload: RougeEvaluationRequest):
  try:
    from ..evaluation.bertscore_eval import evaluate as evaluate_bertscore

    scores = evaluate_bertscore(summary=payload.summary, reference=payload.reference)
    return BertScoreEvaluationResponse(**scores)
  except ModuleNotFoundError as exc:
    raise HTTPException(
      status_code=500,
      detail="BERTScore dependency missing. Install backend requirements first.",
    ) from exc
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(
      status_code=500, detail="Failed to evaluate BERTScore scores."
    ) from exc


@router.post("/evaluate/coherence", response_model=CoherenceEvaluationResponse)
async def evaluate_coherence(payload: CoherenceEvaluationRequest):
  try:
    from ..evaluation.coherence_eval import evaluate as evaluate_coherence

    result = evaluate_coherence(summary=payload.summary)
    return CoherenceEvaluationResponse(**result)
  except ModuleNotFoundError as exc:
    raise HTTPException(
      status_code=500,
      detail="Coherence evaluation dependency missing. Install backend requirements first.",
    ) from exc
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(
      status_code=500, detail="Failed to evaluate coherence."
    ) from exc


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_all_scores(payload: RougeEvaluationRequest):
  try:
    from ..evaluation.bertscore_eval import evaluate as evaluate_bertscore
    from ..evaluation.rouge_eval import evaluate as evaluate_rouge

    rouge_scores = evaluate_rouge(summary=payload.summary, reference=payload.reference)
    bertscore_scores = evaluate_bertscore(
      summary=payload.summary, reference=payload.reference
    )
    return EvaluationResponse(
      rouge=RougeEvaluationResponse(**rouge_scores),
      bertscore=BertScoreEvaluationResponse(**bertscore_scores),
    )
  except ModuleNotFoundError as exc:
    raise HTTPException(
      status_code=500,
      detail="Evaluation dependencies missing. Install backend requirements first.",
    ) from exc
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc
  except Exception as exc:
    raise HTTPException(status_code=500, detail="Failed to evaluate summary.") from exc

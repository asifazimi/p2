from dataclasses import dataclass
from typing import Any, TypeAlias, cast

import torch

from ..models.model_loader import DEFAULT_MODEL_KEY, ModelKey, load_model
from ..preprocessing.text_processor import process_text
from .difficulty_service import DifficultyLevel, apply_difficulty
from .extractive_summarizer import ExtractiveSegment, extractive_summarize
from .glossary_service import GlossaryTerm, build_glossary

# Accept TypedDict segments from the summarizer or plain dicts from the API layer.
SegmentInput: TypeAlias = ExtractiveSegment | dict[str, str | bool]

#  Flow: preprocess text -> tokenize -> generate summary with BART -> decode output

LengthKey = str

_LENGTH_CONFIG: dict[LengthKey, tuple[int, int, float]] = {
  "short": (50, 150, 1.0),
  "medium": (100, 300, 1.2),
  "long": (200, 512, 1.5),
}


@dataclass
class SummarizeResult:
  summary: str
  base_summary: str
  difficulty: DifficultyLevel
  glossary: list[GlossaryTerm]
  segments: list[ExtractiveSegment] | None = None


def summarize(
  text: str,
  *,
  mode: str = "abstractive",
  model_key: ModelKey = DEFAULT_MODEL_KEY,
  length: LengthKey = "medium",
  top_k: int | None = None,
  difficulty: DifficultyLevel = "intermediate",
) -> SummarizeResult:
  if mode == "extractive":
    base_summary, segments = extractive_summarize(text, top_k=top_k)
    return _finalize_result(
      text=text,
      base_summary=base_summary,
      difficulty=difficulty,
      segments=segments,
    )

  if length not in _LENGTH_CONFIG:
    raise ValueError("length must be one of: short, medium, long.")

  processed_text = process_text(text)
  model_bundle = load_model(model_key)
  tokenizer = model_bundle.tokenizer
  model = cast(Any, model_bundle.model)
  source_text = f"{model_bundle.prompt_prefix}{processed_text}"
  min_length, max_length, length_penalty = _LENGTH_CONFIG[length]

  model_device = next(model.parameters()).device
  inputs = tokenizer(
    [source_text],
    max_length=1024,
    truncation=True,
    return_tensors="pt",
  )
  inputs = {key: value.to(model_device) for key, value in inputs.items()}

  with torch.no_grad():
    summary_ids = model.generate(
      **inputs,
      num_beams=6,
      max_length=max_length,
      min_length=min_length,
      length_penalty=length_penalty,
      no_repeat_ngram_size=3,
      early_stopping=True,
    )

  decoded = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
  base_summary = decoded if isinstance(decoded, str) else decoded[0]
  return _finalize_result(
    text=text,
    base_summary=base_summary,
    difficulty=difficulty,
    segments=None,
  )


def adjust_summary_difficulty(
  *,
  base_summary: str,
  source_text: str,
  difficulty: DifficultyLevel,
  segments: list[SegmentInput] | None = None,
) -> SummarizeResult:
  """Re-apply reading level to an existing summary without re-running the model."""
  adjusted = apply_difficulty(base_summary, difficulty)
  adjusted_segments = _adjust_segment_difficulty(segments, difficulty)
  glossary = build_glossary(
    source_text=source_text,
    summary=adjusted,
    difficulty=difficulty,
  )
  return SummarizeResult(
    summary=adjusted,
    base_summary=base_summary,
    difficulty=difficulty,
    glossary=glossary,
    segments=adjusted_segments,
  )


def _segment_text(segment: SegmentInput) -> str:
  if isinstance(segment, dict):
    return str(segment["text"])
  return str(segment.text)


def _segment_selected(segment: SegmentInput) -> bool:
  if isinstance(segment, dict):
    return bool(segment["selected"])
  return bool(segment.selected)


def _adjust_segment_difficulty(
  segments: list[SegmentInput] | None,
  difficulty: DifficultyLevel,
) -> list[ExtractiveSegment] | None:
  if not segments:
    return None

  return [
    ExtractiveSegment(
      text=(
        apply_difficulty(_segment_text(segment), difficulty)
        if _segment_selected(segment)
        else _segment_text(segment)
      ),
      selected=_segment_selected(segment),
    )
    for segment in segments
  ]


def _finalize_result(
  *,
  text: str,
  base_summary: str,
  difficulty: DifficultyLevel,
  segments: list[ExtractiveSegment] | None,
) -> SummarizeResult:
  adjusted = apply_difficulty(base_summary, difficulty)
  glossary = build_glossary(
    source_text=text,
    summary=adjusted,
    difficulty=difficulty,
  )
  return SummarizeResult(
    summary=adjusted,
    base_summary=base_summary,
    difficulty=difficulty,
    glossary=glossary,
    segments=segments,
  )


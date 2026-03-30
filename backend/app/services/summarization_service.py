from dataclasses import dataclass
from typing import Any, cast

import torch

from ..models.model_loader import DEFAULT_MODEL_KEY, ModelKey, load_model
from ..preprocessing.text_processor import process_text
from .extractive_summarizer import ExtractiveSegment, extractive_summarize

#  Flow: preprocess text -> tokenize -> generate summary with BART -> decode output


@dataclass
class SummarizeResult:
  summary: str
  segments: list[ExtractiveSegment] | None = None


def summarize(
  text: str,
  *,
  mode: str = "abstractive",
  model_key: ModelKey = DEFAULT_MODEL_KEY,
) -> SummarizeResult:
  if mode == "extractive":
    summary, segments = extractive_summarize(text)
    return SummarizeResult(summary=summary, segments=segments)

  processed_text = process_text(text)
  model_bundle = load_model(model_key)
  tokenizer = model_bundle.tokenizer
  model = cast(Any, model_bundle.model)
  source_text = f"{model_bundle.prompt_prefix}{processed_text}"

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
      num_beams=4,
      max_length=130,
      min_length=30,
      early_stopping=True,
    )

  decoded = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
  out = decoded if isinstance(decoded, str) else decoded[0]
  return SummarizeResult(summary=out, segments=None)


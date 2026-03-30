from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Literal, Tuple, cast

import torch
import torch.nn as nn
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, PreTrainedModel, PreTrainedTokenizerBase

ModelKey = Literal["bart", "t5"]
DEFAULT_MODEL_KEY: ModelKey = "bart"

MODEL_NAMES: Dict[ModelKey, str] = {
  "bart": "facebook/bart-large-cnn",
  "t5": "t5-small",
}


@dataclass(frozen=True)
class LoadedModel:
  key: ModelKey
  name: str
  tokenizer: PreTrainedTokenizerBase
  model: PreTrainedModel
  prompt_prefix: str = ""


_MODEL_CACHE: Dict[ModelKey, LoadedModel] = {}


def _create_model_bundle(key: ModelKey) -> LoadedModel:
  model_name = MODEL_NAMES[key]
  tokenizer = AutoTokenizer.from_pretrained(model_name)
  model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

  device_str = "cuda" if torch.cuda.is_available() else "cpu"
  model = cast(PreTrainedModel, cast(nn.Module, model).to(device_str))
  model.eval()

  prefix = "summarize: " if key == "t5" else ""
  return LoadedModel(
    key=key,
    name=model_name,
    tokenizer=tokenizer,
    model=model,
    prompt_prefix=prefix,
  )


def load_model(key: ModelKey = DEFAULT_MODEL_KEY) -> LoadedModel:
  if key not in _MODEL_CACHE:
    _MODEL_CACHE[key] = _create_model_bundle(key)
  return _MODEL_CACHE[key]


def preload_models() -> Dict[ModelKey, LoadedModel]:
  for key in MODEL_NAMES:
    load_model(key)
  return dict(_MODEL_CACHE)



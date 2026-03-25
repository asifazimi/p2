from __future__ import annotations

from typing import Dict, Tuple, cast

import torch
import torch.nn as nn
from transformers import BartForConditionalGeneration, BartTokenizer

DEFAULT_BART_MODEL = "facebook/bart-large-cnn" # Default model to use 

_MODEL_CACHE: Dict[str, Tuple[BartTokenizer, BartForConditionalGeneration]] = {}


def load_model(name: str = DEFAULT_BART_MODEL) -> Tuple[BartTokenizer, BartForConditionalGeneration]:
  """
  Load and cache a BART tokenizer/model pair.

  Args:
    name: HuggingFace model id. Defaults to facebook/bart-large-cnn.

  Returns:
    (tokenizer, model) tuple.
  """
  if name in _MODEL_CACHE:
    return _MODEL_CACHE[name]

  tokenizer = BartTokenizer.from_pretrained(name)
  model = BartForConditionalGeneration.from_pretrained(name)

  device_str = "cuda" if torch.cuda.is_available() else "cpu"
  model = cast(BartForConditionalGeneration, cast(nn.Module, model).to(device_str))
  model.eval()

  _MODEL_CACHE[name] = (tokenizer, model)
  return tokenizer, model


if __name__ == "__main__":
  tokenizer, model = load_model()
  print(f"Loaded BART model: {model.config._name_or_path}")
  print(f"Tokenizer vocab size: {tokenizer.vocab_size}")


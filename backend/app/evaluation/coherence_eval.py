from typing import TypedDict

import nltk
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

nltk.download("punkt_tab", quiet=True)
nltk.download("punkt", quiet=True)

_MODEL: SentenceTransformer | None = None
_MODEL_NAME = "all-MiniLM-L6-v2"


def _get_model() -> SentenceTransformer:
  global _MODEL
  if _MODEL is None:
    _MODEL = SentenceTransformer(_MODEL_NAME)
  return _MODEL


class CoherenceResult(TypedDict):
  score: float
  sentence_count: int
  label: str


def _score_to_label(score: float) -> str:
  if score >= 0.75:
    return "Excellent"
  if score >= 0.55:
    return "Good"
  if score >= 0.35:
    return "Fair"
  return "Poor"


def evaluate(summary: str) -> CoherenceResult:
  """
  Measure coherence of a summary without a reference.

  Splits the summary into sentences, encodes them with a sentence transformer,
  then averages the cosine similarity between each consecutive pair.
  A higher score means the sentences are topically consistent with each other.

  Edge case: a single sentence is trivially coherent — returns score 1.0.
  """
  sentences = nltk.sent_tokenize(summary.strip())

  if len(sentences) < 2:
    return {"score": 1.0, "sentence_count": len(sentences), "label": "Excellent"}

  model = _get_model()
  embeddings: np.ndarray = model.encode(sentences, convert_to_numpy=True)

  similarities = [
    float(cosine_similarity(embeddings[i : i + 1], embeddings[i + 1 : i + 2]).flatten()[0])
    for i in range(len(embeddings) - 1)
  ]

  score = float(np.mean(similarities))
  return {
    "score": round(score, 4),
    "sentence_count": len(sentences),
    "label": _score_to_label(score),
  }

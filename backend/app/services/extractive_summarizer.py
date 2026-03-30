from __future__ import annotations

import re
from collections import Counter
from typing import TypedDict

from ..preprocessing.text_processor import process_text

# Minimal English stopwords — avoids NLTK data downloads at runtime.
_STOPWORDS = frozenset(
  {
    "a",
    "an",
    "the",
    "and",
    "or",
    "but",
    "in",
    "on",
    "at",
    "to",
    "for",
    "of",
    "as",
    "by",
    "with",
    "from",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "have",
    "has",
    "had",
    "do",
    "does",
    "did",
    "will",
    "would",
    "could",
    "should",
    "may",
    "might",
    "must",
    "shall",
    "can",
    "this",
    "that",
    "these",
    "those",
    "it",
    "its",
    "they",
    "them",
    "their",
    "there",
    "here",
    "i",
    "you",
    "he",
    "she",
    "we",
    "our",
    "your",
    "his",
    "her",
    "not",
    "no",
    "so",
    "if",
    "than",
    "then",
    "also",
    "just",
    "only",
    "very",
  }
)


class ExtractiveSegment(TypedDict):
  text: str
  selected: bool


def _split_sentences(text: str) -> list[str]:
  """Split on sentence-ending punctuation followed by whitespace."""
  if not text.strip():
    return []
  parts = re.split(r"(?<=[.!?])\s+", text.strip())
  return [p.strip() for p in parts if p.strip()]


def _word_tokens(sentence: str) -> list[str]:
  return re.findall(r"[a-zA-Z']+", sentence.lower())


def _pick_k(n: int) -> int:
  """
  How many sentences to keep: shorter than the full document when possible,
  capped at 5. (So 2 sentences → 1; long docs → up to 5.)
  """
  if n <= 0:
    return 0
  if n == 1:
    return 1
  return min(5, max(1, n - 1))


def _join_sentences(sentences: list[str]) -> str:
  cleaned = [s.strip().rstrip(".") for s in sentences if s.strip()]
  if not cleaned:
    return ""
  return ". ".join(cleaned) + "."


def _score_and_top_k(
  sentences: list[str],
  k: int,
) -> set[int]:
  all_words: list[str] = []
  per_sentence_tokens: list[list[str]] = []
  for s in sentences:
    toks = _word_tokens(s)
    per_sentence_tokens.append(toks)
    all_words.extend(t for t in toks if t not in _STOPWORDS and len(t) > 1)

  if not all_words:
    all_words = [t for row in per_sentence_tokens for t in row]
  freq = Counter(all_words)

  scored: list[tuple[int, float]] = []
  for i, toks in enumerate(per_sentence_tokens):
    score = sum(freq[t] for t in toks)
    scored.append((i, float(score)))

  scored.sort(key=lambda x: x[1], reverse=True)
  top_indices = sorted(idx for idx, _ in scored[:k])
  return set(top_indices)


def extractive_summarize(text: str, top_k: int | None = None) -> tuple[str, list[ExtractiveSegment]]:
  """
  Frequency-based extractive summary: score sentences by sum of word
  frequencies (excluding common stopwords), take top k, restore order.

  Returns the compact summary string and ordered segments over the full
  processed text (selected = part of the summary).
  """
  processed = process_text(text)
  sentences = _split_sentences(processed)
  if not sentences:
    if not processed.strip():
      return "", []
    seg: ExtractiveSegment = {"text": processed, "selected": True}
    return processed, [seg]

  n = len(sentences)
  if top_k is None:
    k = _pick_k(n)
  else:
    if top_k < 1:
      raise ValueError("top_k must be at least 1.")
    k = min(top_k, n)
  if k >= n:
    chosen_indices = set(range(n))
    summary = _join_sentences(sentences)
  else:
    chosen_indices = _score_and_top_k(sentences, k)
    order = sorted(chosen_indices)
    summary = _join_sentences([sentences[i] for i in order])

  segments: list[ExtractiveSegment] = [
    {"text": sentences[i], "selected": i in chosen_indices}
    for i in range(n)
  ]
  return summary, segments

"""Post-summarization reading-level adjustment for students."""

import re
from typing import Literal

from ..data.academic_glossary import (
  ACADEMIC_GLOSSARY,
  BEGINNER_PHRASE_REPLACEMENTS,
  INTERMEDIATE_PHRASE_REPLACEMENTS,
)

DifficultyLevel = Literal["beginner", "intermediate", "academic"]

_MAX_SENTENCE_WORDS_BEGINNER = 22
_MAX_SENTENCE_WORDS_INTERMEDIATE = 32

_EM_DASH = "\u2014"
_EN_DASH = "\u2013"

_SPLIT_PATTERNS = [
  re.compile(r";\s+"),
  re.compile(r",\s+(?=(?:which|who|where|when|although|while|because)\b)", re.I),
  re.compile(rf"\s+{_EM_DASH}\s+"),
  re.compile(rf"\s+{_EN_DASH}\s+"),
]


def apply_difficulty(summary: str, difficulty: DifficultyLevel) -> str:
  """Rewrite a summary for the requested reading level."""
  text = summary.strip()
  if not text or difficulty == "academic":
    return text

  if difficulty == "beginner":
    text = _apply_phrase_replacements(text, BEGINNER_PHRASE_REPLACEMENTS)
    text = _apply_word_simplifications(text, "beginner")
    text = _split_long_sentences(text, _MAX_SENTENCE_WORDS_BEGINNER)
    text = _simplify_connectors(text)
  elif difficulty == "intermediate":
    text = _apply_phrase_replacements(text, INTERMEDIATE_PHRASE_REPLACEMENTS)
    text = _apply_word_simplifications(text, "intermediate")

  text = _normalize_whitespace(text)
  return _format_for_level(text, difficulty)


def _is_inline_replacement(replacement: str) -> bool:
  words = replacement.split()
  return len(words) <= 3 and len(replacement) <= 36


def _apply_phrase_replacements(text: str, replacements: list[tuple[str, str]]) -> str:
  lowered = text.lower()
  result = text
  for source, target in replacements:
    pattern = re.compile(re.escape(source), re.IGNORECASE)
    if pattern.search(lowered):
      result = pattern.sub(target, result)
      lowered = result.lower()
  return result


def _apply_word_simplifications(text: str, difficulty: DifficultyLevel) -> str:
  if difficulty == "academic":
    return text

  def replace_match(match: re.Match[str]) -> str:
    word = match.group(0)
    key = word.lower()
    entry = ACADEMIC_GLOSSARY.get(key)
    if not entry:
      return word
    replacement = entry.get(difficulty, word)
    if replacement == key or replacement == word.lower():
      return word
    if not _is_inline_replacement(replacement):
      return word
    if word.isupper():
      return replacement.upper()
    if word[0].isupper():
      return replacement.capitalize()
    return replacement

  keys = sorted(
    (k for k in ACADEMIC_GLOSSARY if " " not in k and len(k) > 3),
    key=len,
    reverse=True,
  )
  if not keys:
    return text

  pattern = re.compile(r"\b(" + "|".join(re.escape(k) for k in keys) + r")\b", re.I)
  return pattern.sub(replace_match, text)


def _split_long_sentences(text: str, max_words: int) -> str:
  sentences = re.split(r"(?<=[.!?])\s+", text)
  output: list[str] = []

  for sentence in sentences:
    words = sentence.split()
    if len(words) <= max_words:
      output.append(sentence)
      continue

    parts = [sentence]
    for split_pattern in _SPLIT_PATTERNS:
      next_parts: list[str] = []
      for part in parts:
        if len(part.split()) <= max_words:
          next_parts.append(part)
          continue
        chunks = split_pattern.split(part, maxsplit=1)
        if len(chunks) == 2 and chunks[1].strip():
          left, right = chunks[0].rstrip(), chunks[1].lstrip()
          if not left.endswith((".", "!", "?")):
            left = f"{left}."
          next_parts.extend([left, right[0].upper() + right[1:] if right else right])
        else:
          next_parts.append(part)
      parts = next_parts

    for part in parts:
      if len(part.split()) > max_words:
        midpoint = len(part) // 2
        comma_idx = part.find(",", midpoint - 40, midpoint + 40)
        if comma_idx != -1:
          left = part[:comma_idx].strip() + "."
          right = part[comma_idx + 1 :].strip()
          if right:
            right = right[0].upper() + right[1:]
          output.extend([left, right])
          continue
      output.append(part)

  return " ".join(s.strip() for s in output if s.strip())


def _simplify_connectors(text: str) -> str:
  replacements = {
    " furthermore,": " Also,",
    " moreover,": " Also,",
    " consequently,": " So,",
    " therefore,": " So,",
    " thus,": " So,",
    " hence,": " So,",
    " nonetheless,": " Still,",
    " nevertheless,": " Still,",
  }
  result = text
  for source, target in replacements.items():
    result = re.sub(re.escape(source), target, result, flags=re.IGNORECASE)
  return result


def _normalize_whitespace(text: str) -> str:
  text = re.sub(r"\s+", " ", text).strip()
  text = re.sub(r"\s+([,.;:!?])", r"\1", text)
  text = re.sub(r"\.{2,}", ".", text)
  return text


def _format_for_level(text: str, difficulty: DifficultyLevel) -> str:
  """Apply light formatting so reading levels are visually distinct in the UI."""
  if not text:
    return text

  if difficulty == "beginner":
    parts = re.split(r"(?<=[.!?])\s+", text)
    return "\n".join(part.strip() for part in parts if part.strip())

  return text

"""Extract academic terms from text and provide student-friendly definitions."""

import re
from dataclasses import dataclass
from typing import Literal

from ..data.academic_glossary import ACADEMIC_GLOSSARY
from .difficulty_service import DifficultyLevel

_MAX_TERMS = 12

# Multi-word technical patterns common in research papers.
_TERM_PATTERNS = [
  re.compile(
    r"\b(?:[A-Z][a-z]+(?:\s+|-)){0,3}"
    r"(?:network|learning|descent|entropy|attention|embedding|regression|"
    r"classification|analysis|model|architecture|optimization|inference)\b"
  ),
  re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}\b"),
  re.compile(r"\b[a-z]+(?:-[a-z]+)+\b"),
]


@dataclass
class GlossaryTerm:
  term: str
  definition: str


def build_glossary(
  *,
  source_text: str,
  summary: str,
  difficulty: DifficultyLevel = "intermediate",
) -> list[GlossaryTerm]:
  """Build a glossary from source text and summary for the given reading level."""
  combined = f"{source_text}\n{summary}"
  candidates = _collect_candidates(combined, summary)
  glossary: list[GlossaryTerm] = []
  seen: set[str] = set()

  for term in candidates:
    key = term.lower()
    if key in seen:
      continue
    seen.add(key)

    definition = _definition_for_term(term, key, difficulty)
    if definition:
      glossary.append(GlossaryTerm(term=term, definition=definition))
    if len(glossary) >= _MAX_TERMS:
      break

  return glossary


def _collect_candidates(combined: str, summary: str) -> list[str]:
  ordered: list[str] = []
  seen: set[str] = set()

  def add(term: str, *, priority: bool = False) -> None:
    cleaned = _clean_term(term)
    if not cleaned or not _is_valid_term(cleaned):
      return
    key = cleaned.lower()
    if key in seen:
      return
    seen.add(key)
    if priority:
      ordered.insert(0, cleaned)
    else:
      ordered.append(cleaned)

  # Terms appearing in the summary are most useful for students.
  summary_lower = summary.lower()
  for key in sorted(ACADEMIC_GLOSSARY, key=len, reverse=True):
    if key in summary_lower:
      add(_display_form(key, combined), priority=True)

  for pattern in _TERM_PATTERNS:
    for match in pattern.finditer(combined):
      add(match.group(0), priority=match.group(0).lower() in summary_lower)

  for key in ACADEMIC_GLOSSARY:
    if key in combined.lower():
      add(_display_form(key, combined))

  return ordered


def _definition_for_term(term: str, key: str, difficulty: DifficultyLevel) -> str | None:
  entry = ACADEMIC_GLOSSARY.get(key)
  if entry:
    level: Literal["beginner", "intermediate", "academic"] = difficulty
    if level == "academic" and "academic" in entry:
      definition = entry["academic"]
    elif level == "beginner" and "beginner" in entry:
      definition = entry["beginner"]
    else:
      definition = entry.get("intermediate") or entry.get("beginner")
    if definition and _is_explanatory_definition(definition, key):
      return definition
    return None

  if difficulty == "academic" and len(key) > 4:
    return f"Technical term used in this document: {term}."
  if difficulty != "academic" and _looks_technical(term):
    return f"A specialized term from this text: {term}."
  return None


def _is_explanatory_definition(definition: str, key: str) -> bool:
  if len(definition.split()) >= 3:
    return True
  if len(definition) >= 28:
    return True
  return definition.lower() != key and " " in definition


def _looks_technical(term: str) -> bool:
  if "-" in term:
    return True
  if any(ch.isupper() for ch in term[1:]):
    return True
  technical_suffixes = (
    "tion",
    "ment",
    "ness",
    "ivity",
    "ical",
    "esis",
    "ology",
    "ometry",
  )
  lower = term.lower()
  return any(lower.endswith(suffix) for suffix in technical_suffixes)


def _clean_term(term: str) -> str:
  cleaned = term.strip(" \t\n\r\"'()[]{}.,;:")
  cleaned = re.sub(r"\s+", " ", cleaned)
  return cleaned


def _is_valid_term(term: str) -> bool:
  if len(term) < 4:
    return False
  lower = term.lower()
  stopwords = {
    "this",
    "that",
    "with",
    "from",
    "have",
    "were",
    "been",
    "their",
    "which",
    "these",
    "those",
    "paper",
    "study",
    "results",
    "method",
    "methods",
    "approach",
    "using",
    "used",
    "also",
    "however",
    "therefore",
    "figure",
    "table",
    "section",
    "abstract",
    "introduction",
    "conclusion",
  }
  if lower in stopwords:
    return False
  if lower.isdigit():
    return False
  if not re.search(r"[a-zA-Z]", term):
    return False
  return True


def _display_form(key: str, text: str) -> str:
  pattern = re.compile(re.escape(key), re.IGNORECASE)
  match = pattern.search(text)
  if match:
    return match.group(0)
  return key.title() if " " in key else key

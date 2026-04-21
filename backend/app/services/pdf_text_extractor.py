import math
import re

def _normalize_line(line: str) -> str:
  return re.sub(r"\s+", " ", line).strip()


def _import_pymupdf():
  try:
    import pymupdf  # type: ignore[reportMissingImports]

    return pymupdf
  except ModuleNotFoundError:
    # PyMuPDF has historically exposed the `fitz` import path.
    try:
      import fitz  # type: ignore[reportMissingImports]

      return fitz
    except ModuleNotFoundError as exc:
      raise ModuleNotFoundError(
        "PyMuPDF is not installed. Install backend requirements first."
      ) from exc


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
  if not pdf_bytes:
    raise ValueError("Empty PDF file.")

  pymupdf = _import_pymupdf()
  document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
  try:
    if document.page_count == 0:
      raise ValueError("PDF has no pages.")

    pages_lines: list[list[str]] = []
    header_counts: dict[str, int] = {}

    for page in document:
      raw_page_text = page.get_text("text")
      page_text = raw_page_text if isinstance(raw_page_text, str) else ""
      normalized_lines = [_normalize_line(line) for line in page_text.splitlines()]
      normalized_lines = [line for line in normalized_lines if line]
      pages_lines.append(normalized_lines)

      for candidate in normalized_lines[:2]:
        if 3 <= len(candidate) <= 120:
          header_counts[candidate] = header_counts.get(candidate, 0) + 1

    min_repetitions = max(2, math.ceil(document.page_count * 0.6))
    repeated_headers = {
      line for line, count in header_counts.items() if count >= min_repetitions
    }

    cleaned_pages: list[str] = []
    for lines in pages_lines:
      kept_lines = [line for line in lines if line not in repeated_headers]
      page_content = re.sub(r"\s+", " ", " ".join(kept_lines)).strip()
      if page_content:
        cleaned_pages.append(page_content)

    cleaned_text = "\n\n".join(cleaned_pages).strip()
    if not cleaned_text:
      raise ValueError(
        "No extractable text found. Only text-based PDFs are currently supported."
      )

    return cleaned_text
  finally:
    document.close()

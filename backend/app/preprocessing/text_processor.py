import re

DEFAULT_MAX_INPUT_CHARS = 4000


def process_text(text: str, max_chars: int = DEFAULT_MAX_INPUT_CHARS, truncate: bool = True) -> str:
  """
  Clean and control user input for summarization.

  - Removes extra spaces/newlines/tabs.
  - Enforces a max input length.
  - Optionally truncates if text is too long.
  """
  cleaned_text = re.sub(r"\s+", " ", text).strip()

  if len(cleaned_text) <= max_chars:
    return cleaned_text

  if truncate:
    return cleaned_text[:max_chars]

  raise ValueError(f"Input text is too long ({len(cleaned_text)} chars). Max allowed is {max_chars}.")


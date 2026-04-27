import re
from html import unescape
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

MAX_EXTRACTED_CHARS = 120_000


def _is_valid_http_url(url: str) -> bool:
  try:
    parsed = urlparse(url)
  except ValueError:
    return False

  return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _clean_text(value: str) -> str:
  cleaned = value.replace("\x00", " ")
  cleaned = re.sub(r"\s+", " ", cleaned)
  return cleaned.strip()


def _fetch_html(url: str) -> str:
  request = Request(
    url,
    headers={
      "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
      )
    },
  )
  with urlopen(request, timeout=12) as response:
    body = response.read()
  return body.decode("utf-8", errors="ignore")


def _fallback_extract_from_html(html: str) -> str:
  content = re.sub(r"(?is)<(script|style|noscript).*?>.*?</\1>", " ", html)
  content = re.sub(r"(?is)<[^>]+>", " ", content)
  content = unescape(content)
  return _clean_text(content)


def extract_text_from_url(url: str) -> tuple[str, bool, bool]:
  normalized_url = (url or "").strip()
  if not _is_valid_http_url(normalized_url):
    raise ValueError("Invalid URL. Please enter a valid http(s) URL.")

  try:
    from newspaper import Article, fulltext  # type: ignore[reportMissingImports]
  except ImportError as exc:
    raise ImportError(
      "newspaper3k dependencies are missing. Install backend requirements first."
    ) from exc

  html: str | None = None
  extracted_text = ""
  used_fallback = False

  try:
    article = Article(normalized_url)
    article.download()
    article.parse()
    extracted_text = _clean_text(article.text)
  except Exception:
    extracted_text = ""

  if not extracted_text:
    try:
      html = _fetch_html(normalized_url)
    except URLError as exc:
      raise ValueError("Could not fetch the URL content.") from exc
    except TimeoutError as exc:
      raise ValueError("URL fetch timed out.") from exc
    except Exception as exc:
      raise ValueError("Could not fetch the URL content.") from exc

    try:
      extracted_text = _clean_text(fulltext(html))
    except Exception:
      extracted_text = ""

    if not extracted_text:
      used_fallback = True
      extracted_text = _fallback_extract_from_html(html)

  if not extracted_text:
    raise ValueError("Could not extract article content.")

  truncated = False
  if len(extracted_text) > MAX_EXTRACTED_CHARS:
    extracted_text = extracted_text[:MAX_EXTRACTED_CHARS].strip()
    truncated = True

  return extracted_text, truncated, used_fallback

from .file_handler import read_file


def load_text_file(path: str) -> str:
  return read_file(path)


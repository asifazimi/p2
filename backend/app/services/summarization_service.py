from ..models.model_loader import load_model


def summarize(text: str, model_name: str = "default") -> str:
  _ = load_model(model_name)
  return text


from .bertscore import compute_bertscore


def evaluate_bertscore(prediction: str, reference: str):
  return compute_bertscore(prediction, reference)


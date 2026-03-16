from .rouge import compute_rouge


def evaluate_rouge(prediction: str, reference: str):
  return compute_rouge(prediction, reference)


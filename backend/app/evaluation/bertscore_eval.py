from typing import TypedDict

from bert_score import score as bertscore_score


class BertScoreResult(TypedDict):
  precision: float
  recall: float
  f1: float


def evaluate(summary: str, reference: str, *, lang: str = "en") -> BertScoreResult:
  """
  Compare semantic similarity between summary and reference using BERTScore.

  Returns:
  - precision
  - recall
  - f1
  """
  precision, recall, f1 = bertscore_score(
    cands=[summary], refs=[reference], lang=lang, verbose=False
  )
  return {
    "precision": float(precision[0]),
    "recall": float(recall[0]),
    "f1": float(f1[0]),
  }


def evaluate_bertscore(prediction: str, reference: str) -> BertScoreResult:
  """Backward-compatible alias for existing callers."""
  return evaluate(summary=prediction, reference=reference)


def run_manual_examples() -> None:
  """Run a small manual comparison set for quick local validation."""
  examples = [
    {
      "generated_summary": (
        "The city opened new bike lanes to reduce traffic and improve air quality."
      ),
      "reference_summary": (
        "New bike lanes were introduced in the city to lower traffic congestion "
        "and improve the quality of the air."
      ),
    },
    {
      "generated_summary": (
        "Researchers built a small AI model that runs on phones without internet."
      ),
      "reference_summary": (
        "A lightweight AI model was developed to run directly on smartphones "
        "without needing an internet connection."
      ),
    },
  ]

  for index, example in enumerate(examples, start=1):
    result = evaluate(example["generated_summary"], example["reference_summary"])
    print(f"Example {index}")
    print(f"Precision: {result['precision']:.4f}")
    print(f"Recall: {result['recall']:.4f}")
    print(f"F1: {result['f1']:.4f}")
    print()


if __name__ == "__main__":
  run_manual_examples()


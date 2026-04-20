from typing import TypedDict

from rouge_score import rouge_scorer


class RougeScores(TypedDict):
  rouge_1: float
  rouge_2: float
  rouge_l: float


def evaluate(summary: str, reference: str) -> RougeScores:
  """
  Compare a generated summary to a reference summary using ROUGE.

  Returns F1 scores for:
  - ROUGE-1 (word overlap)
  - ROUGE-2 (bigram overlap)
  - ROUGE-L (longest common subsequence)
  """
  scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
  scores = scorer.score(reference, summary)
  return {
    "rouge_1": scores["rouge1"].fmeasure,
    "rouge_2": scores["rouge2"].fmeasure,
    "rouge_l": scores["rougeL"].fmeasure,
  }


def evaluate_rouge(prediction: str, reference: str) -> RougeScores:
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
    score = evaluate(example["generated_summary"], example["reference_summary"])
    print(f"Example {index}")
    print(f"ROUGE-1: {score['rouge_1']:.2f}")
    print(f"ROUGE-2: {score['rouge_2']:.2f}")
    print(f"ROUGE-L: {score['rouge_l']:.2f}")
    print()


if __name__ == "__main__":
  run_manual_examples()


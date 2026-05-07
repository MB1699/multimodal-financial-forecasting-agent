from __future__ import annotations

from transformers import pipeline

from financial_agent_demo.models import SentimentResult


class FinBERTSentimentAnalyzer:
    """Thin wrapper around FinBERT for headline scoring."""

    def __init__(self, model_name: str = "ProsusAI/finbert") -> None:
        self.classifier = pipeline(
            task="text-classification",
            model=model_name,
            tokenizer=model_name,
            truncation=True,
        )

    def analyze(self, headlines: list[str]) -> SentimentResult:
        if not headlines:
            return SentimentResult(label="neutral", score=0.0, positive_ratio=0.5)

        predictions = self.classifier(headlines)
        scored_predictions: list[dict[str, float | str]] = []
        signed_scores: list[float] = []
        label_to_direction = {"positive": 1.0, "neutral": 0.0, "negative": -1.0}

        for headline, prediction in zip(headlines, predictions):
            label = str(prediction["label"]).lower()
            score = float(prediction["score"])
            signed_scores.append(label_to_direction[label] * score)
            scored_predictions.append(
                {
                    "headline": headline,
                    "label": label,
                    "confidence": score,
                }
            )

        average_score = sum(signed_scores) / len(signed_scores)
        if average_score > 0.15:
            label = "positive"
        elif average_score < -0.15:
            label = "negative"
        else:
            label = "neutral"

        positive_ratio = max(0.0, min(1.0, (average_score + 1.0) / 2.0))
        return SentimentResult(
            label=label,
            score=average_score,
            positive_ratio=positive_ratio,
            headline_scores=scored_predictions,
        )


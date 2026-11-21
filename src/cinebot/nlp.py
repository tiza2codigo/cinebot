"""Lenguaje de CineBot: el sentimiento de las reseñas."""
from functools import cache

from transformers import pipeline

from cinebot.ml import MODELS


@cache
def load_classifier():
    return pipeline("text-classification", model=str(MODELS / "sentiment"))


def review_sentiment(text: str) -> str:
    return load_classifier()(text)[0]["label"]


def classify_reviews(texts: list[str]) -> list[str]:
    results = load_classifier()(texts, batch_size=64)
    return [r["label"] for r in results]

"""Servicios de CineBot: los datos y los modelos, cargados una sola vez."""
from functools import cache
from importlib.util import find_spec

import joblib
import pandas as pd

from cinebot.config import settings
from cinebot.data import load_catalog
from cinebot.ml import cosine, movie_vectors

LIGHT = find_spec("torch") is None  # sin el extra ai: modo ligero


class Services:
    def __init__(self):
        data, models = settings.data_dir, settings.models_dir
        self.catalog = load_catalog().set_index("movie_id", drop=False)
        self.reviews = pd.read_csv(data / "review_sentiment.csv")
        self.vectors = movie_vectors(self.catalog)
        self.rating_model = joblib.load(models / "rating.joblib")
        self.like_model = joblib.load(models / "leo.joblib")
        self.posters = data / "posters" / "movies"
        if not LIGHT:
            from cinebot.nlp import load_classifier
            from cinebot.vision import load_model
            self.sentiment = load_classifier()
            self.poster_model = load_model()

    def similar(self, movie_id: int, min_rating: float = 0) -> pd.DataFrame:
        i = self.catalog.index.get_loc(movie_id)
        sims = cosine(self.vectors, self.vectors[i])
        order = sims.argsort()[::-1]
        found = self.catalog.iloc[order[order != i]]
        return found[found["rating"] >= min_rating].head(5)

    def poster_genre(self, movie_id: int) -> str | None:
        path = self.posters / f"{movie_id}.png"
        if LIGHT or not path.exists():
            return None
        from cinebot.vision import predict_poster
        return predict_poster(path)[0]

    def opinion(self, movie_id: int) -> dict:
        found = self.reviews[self.reviews["movie_id"] == movie_id]
        if found.empty:
            return {"count": 0, "positive": None}
        if LIGHT:  # las etiquetas, precalculadas con el mismo modelo
            labels = found["predicted"].tolist()
        else:
            labels = [r["label"] for r in self.sentiment(found["text"].tolist())]
        positive = labels.count("positive") / len(labels)
        return {"count": len(labels), "positive": round(positive, 2)}


@cache
def get_services() -> Services:
    return Services()

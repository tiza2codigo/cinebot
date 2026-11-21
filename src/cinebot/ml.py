"""Modelos de CineBot: el predictor de notas y el recomendador."""
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from cinebot.config import settings
from cinebot.data import DATA, load_catalog

MODELS = settings.models_dir
NUMERIC = ["duration_min", "year", "budget_musd"]
CATEGORIES = ["genre", "country", "director"]


def pipeline(numeric: list, categories: list, model) -> Pipeline:
    numbers = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    prep = ColumnTransformer([
        ("num", numbers, numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categories),
    ])
    return Pipeline([("prep", prep), ("model", model)])


def train(model, data: pd.DataFrame, target: str, name: str) -> float:
    scores = cross_val_score(model, data, data[target], cv=5)
    model.fit(data, data[target])
    MODELS.mkdir(exist_ok=True)
    joblib.dump(model, MODELS / f"{name}.joblib")
    return scores.mean()


def train_rating_model() -> float:
    model = pipeline(NUMERIC, CATEGORIES, LinearRegression())
    return train(model, load_catalog(), "rating", "rating")


def predict_rating(movie: dict) -> float:
    model = joblib.load(MODELS / "rating.joblib")
    return float(model.predict(pd.DataFrame([movie]))[0])


def movie_vectors(catalog: pd.DataFrame) -> np.ndarray:
    numbers = catalog[["rating", "duration_min", "year"]].copy()
    numbers["log_budget"] = np.log(catalog["budget_musd"])
    scaled = StandardScaler().fit_transform(numbers)
    genres = pd.get_dummies(catalog["genre"]).to_numpy(dtype=float)
    return np.hstack([scaled, genres])


def cosine(vectors: np.ndarray, target: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1) * np.linalg.norm(target)
    return vectors @ target / norms


def similar_movies(title: str, k: int = 5) -> pd.DataFrame:
    catalog = load_catalog()
    matches = catalog.index[catalog["title"] == title]
    if matches.empty:
        raise KeyError(title)
    i = matches[0]
    vectors = movie_vectors(catalog)
    sims = cosine(vectors, vectors[i])
    order = sims.argsort()[::-1]
    order = order[order != i][:k]  # sin la propia película
    similar = catalog.iloc[order].copy()
    similar["similarity"] = sims[order]
    return similar


def train_like_model() -> float:
    likes = pd.read_csv(DATA / "leo_likes.csv")
    data = likes.merge(load_catalog(), on="movie_id")
    model = pipeline(["rating", "duration_min", "year"], ["genre"],
                     LogisticRegression())
    return train(model, data, "liked", "leo")


def movie_sentiment() -> pd.DataFrame:
    reviews = pd.read_csv(DATA / "review_sentiment.csv")
    reviews["positive"] = reviews["predicted"] == "positive"
    return reviews.groupby("movie_id").agg(
        reviews=("positive", "size"),
        positive=("positive", "mean"),
    )


def recommend(title: str, k: int = 5) -> pd.DataFrame:
    similar = similar_movies(title, k=20)
    model = joblib.load(MODELS / "leo.joblib")
    similar["like"] = model.predict_proba(similar)[:, 1]
    liked = similar[similar["like"] >= 0.5]
    liked = liked.join(movie_sentiment(), on="movie_id")
    return liked.sort_values("positive", ascending=False).head(k)


def movie_reviews(title: str) -> pd.DataFrame:
    catalog = load_catalog()
    ids = catalog.loc[catalog["title"] == title, "movie_id"]
    if ids.empty:
        raise KeyError(title)
    reviews = pd.read_csv(DATA / "review_sentiment.csv")
    return reviews[reviews["movie_id"] == ids.iloc[0]]

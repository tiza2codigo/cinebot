import joblib
import pytest

from cinebot.data import load_catalog
from cinebot.ml import MODELS, similar_movies

TITLE = "La sombra fría"


def test_similar_movies_returns_k():
    assert len(similar_movies(TITLE, k=3)) == 3


def test_similar_movies_skips_itself():
    titles = similar_movies(TITLE, k=10)["title"]
    assert TITLE not in titles.values


def test_rating_model_between_0_and_10():
    model = joblib.load(MODELS / "rating.joblib")
    ratings = model.predict(load_catalog())
    assert ratings.min() >= 0 and ratings.max() <= 10


def test_unknown_title_raises():
    with pytest.raises(KeyError):
        similar_movies("Matrix")

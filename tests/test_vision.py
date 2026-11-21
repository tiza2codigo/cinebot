from cinebot.data import DATA
from cinebot.vision import predict_poster

POSTER = DATA / "posters" / "horror" / "0255.png"


def test_predict_poster_horror():
    genre, prob = predict_poster(POSTER)
    assert genre == "Terror"
    assert 0.5 < prob <= 1

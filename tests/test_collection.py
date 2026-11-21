from cinebot.models import Collection, Movie


def sample() -> Collection:
    mine = Collection("Test")
    mine.add(Movie("Matrix", 1999, 8.7))
    mine.add(Movie("Coco", 2017, 8.4))
    mine.add(Movie("Regreso al futuro", 1985, 9.1))
    return mine


def test_best_empty():
    assert Collection("Test").best(3) == []


def test_best_more_than_available():
    assert len(sample().best(10)) == 3


def test_best_normal():
    titles = [movie.title for movie in sample().best(2)]
    assert titles == ["Regreso al futuro", "Matrix"]


def test_search_ignores_case():
    titles = [movie.title for movie in sample().search("MAT")]
    assert titles == ["Matrix"]


def test_search_no_match():
    assert sample().search("titanic") == []

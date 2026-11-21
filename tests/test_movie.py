import pytest

from cinebot.models import Movie


def test_old_movie_is_classic():
    alien = Movie("Alien", 1979, 8.5)
    assert alien.is_classic()


def test_recent_movie_is_not_classic():
    coco = Movie("Coco", 2017, 8.4)
    assert not coco.is_classic()


def test_rate_changes_rating():
    coco = Movie("Coco", 2017, 8.4)
    coco.rate(9.1)
    assert coco.rating == 9.1


def test_rate_rejects_eleven():
    coco = Movie("Coco", 2017, 8.4)
    with pytest.raises(ValueError):
        coco.rate(11)
    assert coco.rating == 8.4

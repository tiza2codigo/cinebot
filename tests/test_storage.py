import pytest

from cinebot.models import Collection, Movie
from cinebot.storage import load, save


def test_load_missing_file(tmp_path):
    collection = load(tmp_path / "movies.json")
    assert len(collection) == 0


def test_save_and_load(tmp_path):
    path = tmp_path / "movies.json"
    mine = Collection("Test")
    mine.add(Movie("Coco", 2017, 8.4))
    save(mine, path)
    assert load(path).movies == mine.movies


def test_load_broken_file(tmp_path):
    path = tmp_path / "movies.json"
    path.write_text("[{", encoding="utf-8")
    with pytest.raises(ValueError):
        load(path)

import json
from dataclasses import asdict
from pathlib import Path

from cinebot.models import Collection, Movie

DATA_FILE = Path("movies.json")


def load(path: Path = DATA_FILE) -> Collection:
    collection = Collection("Mi colección")
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return collection
    for item in json.loads(text):
        collection.add(Movie(**item))
    return collection


def save(collection: Collection, path: Path = DATA_FILE) -> None:
    data = [asdict(movie) for movie in collection]
    text = json.dumps(data, indent=2, ensure_ascii=False)
    path.write_text(text, encoding="utf-8")

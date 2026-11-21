"""Recuperación de CineBot: las fichas del catálogo, en Chroma."""
from functools import cache

import chromadb
import pandas as pd
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from cinebot.data import DATA, load_catalog

INDEX = DATA.parent / "index"
EMBEDDINGS = "paraphrase-multilingual-MiniLM-L12-v2"


@cache
def cards():
    client = chromadb.PersistentClient(path=str(INDEX))
    embed = SentenceTransformerEmbeddingFunction(model_name=EMBEDDINGS)
    return client.get_or_create_collection("cards", embedding_function=embed,
                                           metadata={"hnsw:space": "cosine"})


def card(movie, reviews: list[str]) -> str:
    head = f"{movie.title} ({movie.year}) · {movie.genre} · nota {movie.rating}"
    return "\n".join([head, movie.synopsis, *reviews])


def build_index() -> int:
    synopses = pd.read_csv(DATA / "synopses.csv")
    catalog = load_catalog().merge(synopses, on="movie_id")
    reviews = pd.read_csv(DATA / "review_texts.csv")
    first = reviews.groupby("movie_id")["text"].apply(lambda t: list(t.head(2)))
    docs = [card(m, first.get(m.movie_id, [])) for m in catalog.itertuples()]
    ids = [str(i) for i in catalog["movie_id"]]
    metas = [{"title": title} for title in catalog["title"]]
    for start in range(0, len(docs), 1000):
        part = slice(start, start + 1000)
        cards().add(ids=ids[part], documents=docs[part], metadatas=metas[part])
    return cards().count()


def search(question: str, k: int = 4) -> list[dict]:
    found = cards().query(query_texts=[question], n_results=k)
    return [meta | {"card": doc}
            for meta, doc in zip(found["metadatas"][0], found["documents"][0])]

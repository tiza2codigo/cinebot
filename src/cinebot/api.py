"""La API de CineBot: el catálogo, el recomendador y el asistente."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from cinebot.card import movie_card
from cinebot.config import settings
from cinebot.data import load_catalog
from cinebot.light import answer
from cinebot.ml import recommend

logging.basicConfig(level=settings.log_level, format="%(levelname)s:     %(name)s · %(message)s")

COLUMNS = ["movie_id", "title", "year", "genre", "rating"]
state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["catalog"] = load_catalog()
    yield


app = FastAPI(title="CineBot", lifespan=lifespan)


class Question(BaseModel):
    question: str
    history: list[dict] = []


class RecommendRequest(BaseModel):
    title: str
    k: int = 5
    min_rating: float = 0.0


def rows(movies) -> list[dict]:
    return movies[COLUMNS].to_dict(orient="records")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "mode": settings.mode}


@app.get("/movies")
def movies(genre: str | None = None, min_rating: float = 0.0) -> list[dict]:
    catalog = state["catalog"]
    found = catalog[catalog["rating"] >= min_rating]
    if genre:
        found = found[found["genre"].str.lower() == genre.lower()]
    return rows(found.nlargest(10, "rating"))


@app.get("/movies/{movie_id}")
def movie(movie_id: int) -> dict:
    catalog = state["catalog"]
    found = catalog[catalog["movie_id"] == movie_id]
    if found.empty:
        raise HTTPException(404, "Esa película no existe")
    return rows(found)[0]


@app.get("/movies/{movie_id}/card")
def card(movie_id: int) -> dict:
    try:
        return movie_card(movie_id)
    except KeyError:
        raise HTTPException(404, "Esa película no existe")


@app.get("/titles")
def titles() -> list[str]:
    return sorted(state["catalog"]["title"])


@app.post("/recommend")
def recommend_movies(request: RecommendRequest) -> list[dict]:
    try:
        found = recommend(request.title, k=20)
    except KeyError:
        raise HTTPException(404, "Esa película no está en el catálogo")
    found = found[found["rating"] >= request.min_rating]
    return rows(found.head(request.k))


@app.post("/ask")
def ask(request: Question) -> dict:
    if settings.mode == "light":
        return {"answer": answer(request.question), "sources": [], "calls": []}
    from cinebot.assistant import Assistant

    bot = Assistant()
    bot.messages = request.history
    reply = bot.ask(request.question)
    return {"answer": reply, "sources": bot.sources, "calls": bot.calls}

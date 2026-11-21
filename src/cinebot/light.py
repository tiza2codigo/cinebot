"""Modo ligero de CineBot: responde con el catálogo y el recomendador, sin LLM."""
from cinebot.data import load_catalog
from cinebot.ml import recommend
from cinebot.stats import count_genre

CATALOG = load_catalog()


def quote(titles) -> str:
    return ", ".join(f"«{title}»" for title in titles)


def find_title(question: str) -> str | None:
    text = question.lower()
    titles = [t for t in CATALOG["title"] if t.lower() in text]
    return max(titles, key=len) if titles else None


def find_genre(question: str) -> str | None:
    text = question.lower()
    genres = CATALOG["genre"].unique()
    return next((g for g in genres if g.lower() in text), None)


def answer(question: str) -> str:
    title, genre = find_title(question), find_genre(question)
    if title:
        if "parecid" in question.lower():
            return "Te gustarán: " + quote(recommend(title, k=3)["title"])
        movie = CATALOG[CATALOG["title"] == title].iloc[0]
        return f"«{title}» ({movie.year}) · {movie.genre} · nota {movie.rating}"
    if genre:
        count_genre(genre)
        best = CATALOG[CATALOG["genre"] == genre].nlargest(3, "rating")
        return f"Lo mejor de {genre.lower()}: " + quote(best["title"])
    return "Solo sé de títulos y géneros. Prueba con: lo mejor de terror."

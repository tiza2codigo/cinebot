"""Modo ligero de CineBot: responde con el catálogo y el recomendador, sin LLM."""
from cinebot.data import load_catalog
from cinebot.ml import recommend
from cinebot.stats import count_genre

CATALOG = load_catalog()


def quote(titles) -> str:
    return ", ".join(f"«{title}»" for title in titles)


def answer(question: str) -> str:
    text = question.lower()
    titles = [t for t in CATALOG["title"] if t.lower() in text]
    if titles:
        title = max(titles, key=len)
        if "parecid" in text:
            return "Te gustarán: " + quote(recommend(title, k=3)["title"])
        movie = CATALOG[CATALOG["title"] == title].iloc[0]
        return f"«{title}» ({movie.year}) · {movie.genre} · nota {movie.rating}"
    for genre in CATALOG["genre"].unique():
        if genre.lower() in text:
            count_genre(genre)
            best = CATALOG[CATALOG["genre"] == genre].nlargest(3, "rating")
            return f"Lo mejor de {genre.lower()}: " + quote(best["title"])
    return "Solo sé de títulos y géneros. Prueba con: lo mejor de terror."

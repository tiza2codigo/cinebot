"""Herramientas de CineBot: el modelo las pide y el programa las ejecuta."""
from cinebot.data import load_catalog
from cinebot.ml import movie_reviews, recommend
from cinebot.rag import cards


def lines(movies) -> str:
    rows = [f"{m.title} ({m.year}) · nota {m.rating}" for m in movies.itertuples()]
    return "\n".join(rows)


def get_movie(title: str) -> str:
    """Da la ficha de una película del catálogo: año, género, nota y sinopsis.

    Args:
        title: el título exacto de una película del catálogo
    """
    found = cards().get(where={"title": title})["documents"]
    return found[0] if found else f"{title} no está en el catálogo."


def search_catalog(genre: str, min_rating: float) -> str:
    """Busca las mejores películas del catálogo de un género.

    Args:
        genre: el género, como Comedia, Terror o Ciencia ficción
        min_rating: la nota mínima, de 0 a 10
    """
    catalog = load_catalog()
    same = catalog["genre"].str.lower() == genre.lower()
    found = catalog[same & (catalog["rating"] >= float(min_rating))]
    return lines(found.nlargest(3, "rating")) or "No hay ninguna."


def similar_to(title: str) -> str:
    """Recomienda películas parecidas a una del catálogo que le gustarán a Leo.

    Args:
        title: el título exacto de una película del catálogo
    """
    try:
        movies = recommend(title, k=3)
    except KeyError:
        return f"{title} no está en el catálogo."
    return lines(movies) or "Ninguna parecida le va a gustar."


def reviews_summary(title: str) -> str:
    """Resume lo que opina la gente de una película del catálogo.

    Args:
        title: el título exacto de una película del catálogo
    """
    try:
        reviews = movie_reviews(title)
    except KeyError:
        return f"{title} no está en el catálogo."
    if reviews.empty:
        return f"{title} todavía no tiene reseñas."
    positive = (reviews["predicted"] == "positive").mean()
    return f"{title}: {len(reviews)} reseñas, {positive:.0%} positivas"


TOOLS = {f.__name__: f for f in [get_movie, search_catalog,
                                 similar_to, reviews_summary]}


def run_tool(name: str, args: dict) -> str:
    try:
        return TOOLS[name](**args)
    except (KeyError, TypeError, ValueError) as error:
        return f"Error: {error!r}"

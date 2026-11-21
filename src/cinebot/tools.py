"""Herramientas de CineBot: el modelo las pide y el programa las ejecuta."""
from cinebot import card
from cinebot.data import load_catalog
from cinebot.services import get_services


def lines(movies) -> str:
    rows = [f"«{m.title}» ({m.year}) · nota {m.rating}" for m in movies.itertuples()]
    return "\n".join(rows)


def movie_card(title: str) -> str:
    """Da la ficha de una película concreta: qué opina la gente,
    si le gustará a Leo y cinco películas parecidas.

    Args:
        title: el título exacto de una película del catálogo
    """
    catalog = get_services().catalog
    ids = catalog.index[catalog["title"] == title]
    if ids.empty:
        return f"{title} no está en el catálogo."
    c = card.movie_card(ids[0])
    reviews = c["reviews"]
    opinion = (f"{reviews['count']} reseñas, {reviews['positive']:.0%} positivas"
               if reviews["count"] else "sin reseñas")
    similar = ", ".join(f"«{m['title']}»" for m in c["similar"])
    return "\n".join([
        f"«{c['title']}» ({c['year']}) · {c['genre']} · nota {c['rating']}",
        f"Nota predicha: {c['predicted_rating']} · A Leo le gustará: {c['leo_likes']:.0%}",
        f"Qué opina la gente: {opinion}",
        f"Parecidas: {similar}",
        f"Por qué: {c['explanation']}",
    ])


def search_catalog(genre: str, min_rating: float) -> str:
    """Busca las mejores películas de un género, como Comedia o Terror.

    Args:
        genre: el género, como Comedia, Terror o Ciencia ficción
        min_rating: la nota mínima, de 0 a 10
    """
    catalog = load_catalog()
    same = catalog["genre"].str.lower() == genre.lower()
    found = catalog[same & (catalog["rating"] >= float(min_rating))]
    best = found.nlargest(3, "rating")
    if best.empty:
        return "No hay ninguna."
    return f"Las mejores de {genre} con nota {min_rating} o más:\n" + lines(best)


TOOLS = {f.__name__: f for f in [movie_card, search_catalog]}


def run_tool(name: str, args: dict) -> str:
    try:
        return TOOLS[name](**args)
    except (KeyError, TypeError, ValueError) as error:
        return f"Error: {error!r}"

"""La ficha completa de una película: todos los modelos de CineBot juntos."""
from cinebot.services import get_services

SIMILAR = ["title", "genre", "rating"]


def explain(movie, similar) -> str:
    if similar.empty:
        return "No hay parecidas con esa nota."
    length = (similar["duration_min"] - movie["duration_min"]).abs()
    shared = {
        "el género": (similar["genre"] == movie["genre"]).sum(),
        "la década": (similar["year"] // 10 == movie["year"] // 10).sum(),
        "la duración": (length <= 15).sum(),
        "la nota": ((similar["rating"] - movie["rating"]).abs() <= 1).sum(),
    }
    first, second = sorted(shared, key=shared.get, reverse=True)[:2]
    n = len(similar)
    return (f"Se parecen en {first} ({shared[first]} de {n}) "
            f"y en {second} ({shared[second]} de {n}).")


def movie_card(movie_id: int, min_rating: float = 0) -> dict:
    s = get_services()
    row = s.catalog.loc[[movie_id]]
    movie = row.iloc[0]
    similar = s.similar(movie_id, min_rating)
    return {
        "title": movie["title"],
        "year": int(movie["year"]),
        "genre": movie["genre"],
        "rating": float(movie["rating"]),
        "predicted_rating": round(float(s.rating_model.predict(row)[0]), 1),
        "leo_likes": round(float(s.like_model.predict_proba(row)[0, 1]), 2),
        "poster_genre": s.poster_genre(movie_id),
        "reviews": s.opinion(movie_id),
        "similar": similar[SIMILAR].to_dict("records"),
        "explanation": explain(movie, similar),
    }

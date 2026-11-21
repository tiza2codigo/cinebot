import sys

import pandas as pd

from cinebot.ml import movie_reviews, recommend
from cinebot.models import Collection, Movie
from cinebot.storage import load, save
from cinebot.vision import predict_poster

MENU = ("1 Añadir · 2 Ver · 3 Valorar · 4 Mejores · 5 Buscar\n"
        "6 Recomendar · 7 Adivinar género · 8 Opiniones · 9 Salir")


def ask_int(prompt: str, low: int, high: int) -> int:
    if low > high:
        raise ValueError("low no puede ser mayor que high")
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("Escribe un número entero.")
        else:
            if low <= number <= high:
                return number
            print(f"Tiene que estar entre {low} y {high}.")


def show(movies) -> None:
    for number, movie in enumerate(movies, start=1):
        print(f"{number}. {movie}")


def add_movie(collection: Collection) -> None:
    title = input("Título: ")
    year = ask_int("Año: ", 1888, 2030)
    rating = ask_int("Nota (0-10): ", 0, 10)
    collection.add(Movie(title, year, rating))
    print(f"Añadida: {title}")


def rate_movie(collection: Collection) -> None:
    if not collection:
        print("La colección está vacía.")
        return
    show(collection)
    number = ask_int("¿Cuál? ", 1, len(collection))
    movie = collection.movies[number - 1]
    movie.rate(ask_int("Nueva nota (0-10): ", 0, 10))
    print(f"{movie.title}: {movie.rating}")


def recommend_movies() -> None:
    title = input("Película del catálogo: ")
    try:
        movies = recommend(title)
    except KeyError:
        print("No está en el catálogo.")
        return
    if movies.empty:
        print("Ninguna parecida te va a gustar.")
    for m in movies.itertuples():
        people = "sin reseñas"
        if pd.notna(m.positive):
            people = f"{m.positive:.0%} de {m.reviews:.0f}"
        print(f"{m.title} ({m.year}) · {m.like:.0%} · gente: {people}")


def guess_genre() -> None:
    path = input("Ruta del cartel: ")
    try:
        genre, prob = predict_poster(path)
    except FileNotFoundError:
        print("No encuentro ese archivo.")
        return
    print(f"Parece {genre}, con un {prob:.0%}")

def people_say() -> None:
    title = input("Película del catálogo: ")
    try:
        reviews = movie_reviews(title)
    except KeyError:
        print("No está en el catálogo.")
        return
    if reviews.empty:
        print("Todavía no tiene reseñas.")
        return
    positive = (reviews["predicted"] == "positive").mean()
    print(f"{len(reviews)} reseñas · {positive:.0%} positivas")
    for text in reviews["text"].head(2):
        print(f"  «{text}»")


def chat() -> None:
    from cinebot.assistant import Assistant

    bot = Assistant()
    print("CineBot: ¡Hola! ¿Qué te apetece ver? (salir para terminar)")
    while True:
        question = input("Tú: ")
        if question.lower() == "salir":
            break
        reply = bot.ask(question)
        for call in bot.calls:
            print(f"  [{call}]")
        print(f"CineBot: {reply}")
        print(f"  fuentes: {' · '.join(bot.sources)}")


def main() -> None:
    if sys.argv[1:] == ["chat"]:
        chat()
        return
    collection = load()
    print(collection)
    while True:
        print(MENU)
        option = ask_int("Opción: ", 1, 9)
        if option == 1:
            add_movie(collection)
            save(collection)
        elif option == 2:
            show(collection)
        elif option == 3:
            rate_movie(collection)
            save(collection)
        elif option == 4:
            show(collection.best(3))
        elif option == 5:
            show(collection.search(input("Buscar: ")))
        elif option == 6:
            recommend_movies()
        elif option == 7:
            guess_genre()
        elif option == 8:
            people_say()
        else:
            print("¡Hasta pronto!")
            break

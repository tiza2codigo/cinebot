from dataclasses import dataclass, field


@dataclass
class Movie:
    title: str
    year: int
    rating: float

    def __str__(self) -> str:
        return f"{self.title} ({self.year}) · {self.rating}"

    def is_classic(self, cutoff: int = 1990) -> bool:
        return self.year < cutoff

    def rate(self, new_rating: float) -> None:
        if new_rating < 0 or new_rating > 10:
            raise ValueError("La nota debe estar entre 0 y 10")
        self.rating = new_rating


@dataclass
class Collection:
    name: str
    movies: list[Movie] = field(default_factory=list)

    def __str__(self) -> str:
        return f"{self.name}: {len(self)} películas"

    def __len__(self) -> int:
        return len(self.movies)

    def __iter__(self):
        return iter(self.movies)

    def add(self, movie: Movie) -> None:
        self.movies.append(movie)

    def best(self, n: int) -> list[Movie]:
        return sorted(self.movies, key=lambda m: m.rating, reverse=True)[:n]

    def search(self, text: str) -> list[Movie]:
        return [m for m in self.movies if text.lower() in m.title.lower()]

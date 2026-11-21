from cinebot.data import load_catalog
from cinebot.ml import movie_sentiment

titles = load_catalog().set_index("movie_id")["title"]
people = movie_sentiment().join(titles)
popular = people[people["reviews"] >= 10]
ranking = popular.sort_values("positive", ascending=False).round(2)
print(ranking.head())
print(ranking.tail(3))

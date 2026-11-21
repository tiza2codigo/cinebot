import time

import pandas as pd

from cinebot.data import DATA
from cinebot.nlp import classify_reviews

reviews = pd.read_csv(DATA / "review_texts.csv")
start = time.perf_counter()
reviews["predicted"] = classify_reviews(reviews["text"].tolist())
print(f"{len(reviews)} reseñas en {time.perf_counter() - start:.0f} s")
hits = (reviews["predicted"] == reviews["sentiment"]).mean()
print(f"Coinciden con la etiqueta: {hits:.1%}")
reviews.to_csv(DATA / "review_sentiment.csv", index=False)

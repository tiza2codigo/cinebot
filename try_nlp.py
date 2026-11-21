import time

from cinebot.nlp import review_sentiment

for text in ["Me encantó el guion. Un diez.",
             "Muy decepcionante. No la recomiendo."]:
    start = time.perf_counter()
    label = review_sentiment(text)
    print(f"{label} en {time.perf_counter() - start:.2f} s")

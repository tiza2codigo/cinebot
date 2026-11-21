import time

from cinebot.rag import build_index, search

start = time.perf_counter()
total = build_index()
print(f"{total} fichas en {time.perf_counter() - start:.0f} s")
for card in search("una nave perdida en el espacio"):
    print(card["card"].splitlines()[0])

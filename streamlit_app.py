"""La web de CineBot: con la API, el asistente completo; sin ella, el modo ligero."""
import logging
import os
import time
from importlib.metadata import version

import httpx
import streamlit as st

from cinebot.card import movie_card
from cinebot.config import settings
from cinebot.light import CATALOG, answer
from cinebot.ml import recommend

logging.basicConfig(level=settings.log_level,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("cinebot")
COLUMNS = ["title", "year", "genre", "rating"]
API = os.environ.get("CINEBOT_API")  # en la nube no hay API: modo ligero


@st.cache_resource
def started() -> float:
    log.info("CineBot %s arrancado", version("cinebot"))
    return time.time()


def reply_to(question: str) -> str:
    if not API:
        return answer(question)
    data = {"question": question, "history": st.session_state.messages}
    return httpx.post(f"{API}/ask", json=data, timeout=120).json()["answer"]


st.title("CineBot")
chat, sheet, recs = st.tabs(["Chat", "Ficha", "Recomendaciones"])
if "messages" not in st.session_state:
    st.session_state.messages = []

with chat:
    box = st.container(height=380)
    for message in st.session_state.messages:
        box.chat_message(message["role"]).write(message["content"])
    question = st.chat_input("Pregúntale a CineBot")
    if question:
        start = time.perf_counter()
        reply = reply_to(question)
        log.info("chat: %.0f ms", (time.perf_counter() - start) * 1000)
        box.chat_message("user").write(question)
        box.chat_message("assistant").write(reply)
        st.session_state.messages += [{"role": "user", "content": question},
                                      {"role": "assistant", "content": reply}]

with sheet:
    title = st.selectbox("Película", sorted(CATALOG["title"]), index=None, placeholder="Elige una película")
    if title:
        movie_id = CATALOG.loc[CATALOG["title"] == title, "movie_id"].iloc[0]
        card = movie_card(int(movie_id))
        rating, predicted, leo = st.columns(3)
        rating.metric("Nota", card["rating"])
        predicted.metric("Nota predicha", card["predicted_rating"])
        leo.metric("A Leo le gustará", f"{card['leo_likes']:.0%}")
        reviews = card["reviews"]
        if reviews['count']:
            st.write(f"Qué opina la gente: {reviews['count']} reseñas, "
                     f"{reviews['positive']:.0%} positivas")
        st.write(f"Género del cartel: {card['poster_genre'] or 'solo en local'}")
        st.dataframe(card["similar"], hide_index=True)
        st.caption(card["explanation"])

with recs:
    title = st.selectbox("Una película que te guste", sorted(CATALOG["title"]))
    min_rating = st.slider("Nota mínima", 0.0, 10.0, 7.0, step=0.5)
    if st.button("Recomendar"):
        found = recommend(title, k=20)
        found = found[found["rating"] >= min_rating].head(5)
        log.info("recomendar: %s -> %d películas", title, len(found))
        st.dataframe(found[COLUMNS], hide_index=True)

minutes = round((time.time() - started()) / 60)
st.caption(f"CineBot v{version('cinebot')} · {minutes} min en marcha")

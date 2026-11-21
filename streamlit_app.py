"""CineBot en Streamlit Community Cloud: web y modo ligero en un proceso."""
import logging
import time
from importlib.metadata import version

import streamlit as st

from cinebot.config import settings
from cinebot.light import CATALOG, answer
from cinebot.ml import recommend

logging.basicConfig(level=settings.log_level,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("cinebot")
COLUMNS = ["title", "year", "genre", "rating"]


@st.cache_resource
def started() -> float:
    log.info("CineBot %s arrancado", version("cinebot"))
    return time.time()


st.title("CineBot")
chat, recs = st.tabs(["Chat", "Recomendaciones"])
if "messages" not in st.session_state:
    st.session_state.messages = []

with chat:
    box = st.container(height=380)
    for message in st.session_state.messages:
        box.chat_message(message["role"]).write(message["content"])
    question = st.chat_input("Pregúntale a CineBot")
    if question:
        start = time.perf_counter()
        reply = answer(question)
        log.info("chat: %.0f ms", (time.perf_counter() - start) * 1000)
        box.chat_message("user").write(question)
        box.chat_message("assistant").write(reply)
        st.session_state.messages += [{"role": "user", "content": question},
                                      {"role": "assistant", "content": reply}]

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

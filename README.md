# CineBot

[![CI](https://github.com/tiza2codigo/cinebot/actions/workflows/ci.yml/badge.svg)](https://github.com/tiza2codigo/cinebot/actions/workflows/ci.yml)

El asistente de cine del curso en vídeo **«Python para IA: de Cero a Experto»**, del canal **Tiza y Código**. Es el proyecto que el alumno construye a lo largo del curso, del primer `print` al despliegue en la nube: un catálogo de 5.000 películas, un recomendador, modelos de machine learning, visión y lenguaje, un chat con un LLM local y RAG, una API y una web.

*English summary [below](#english-summary).*

**Demo pública:** <https://cinebot-curso.streamlit.app> (modo ligero, sin LLM).

> Todos los datos de este repositorio son **sintéticos**: las películas, los directores, las reseñas, las sinopsis y los gustos de Leo se han inventado para el curso. Más detalles en [`data/README.md`](data/README.md).

## Qué hace

- **Chat:** responde preguntas sobre el catálogo («lo mejor de terror», «películas parecidas a…»). En el modo completo lo hace un LLM local con Ollama, con RAG sobre las fichas de las películas y herramientas (*tool calling*).
- **Ficha de una película:** la nota, la nota que predice un modelo de regresión, la probabilidad de que le guste a Leo (un clasificador), lo que opina la gente (sentimiento de las reseñas), el género que sugiere el cartel (una red convolucional) y las películas parecidas, con una explicación.
- **Recomendaciones:** películas parecidas por similitud del coseno, filtradas por nota.
- **API** con FastAPI, **web** con Streamlit y **menú de terminal**.

## Instalación en local

Necesitas [uv](https://docs.astral.sh/uv/) (instala él mismo Python 3.12 si no lo tienes) y Git.

```
git clone https://github.com/tiza2codigo/cinebot.git
cd cinebot
uv sync
```

`uv sync` instala el modo ligero: las dependencias básicas, la web y las de desarrollo. Para comprobar que todo va bien:

```
uv run ruff check
uv run pytest
```

## Modo ligero y modo completo

| | Modo ligero | Modo completo |
|---|---|---|
| Dónde | Streamlit Community Cloud (la demo) o tu equipo | Tu equipo |
| Chat | Reglas sobre el catálogo y el recomendador, sin LLM | LLM local (`llama3.2:3b`) con Ollama, RAG en Chroma y herramientas |
| Sentimiento de las reseñas | Etiquetas precalculadas (`data/review_sentiment.csv`) | Modelo de lenguaje afinado en el curso |
| Género del cartel | No disponible | Red convolucional (ResNet18) entrenada en el curso |
| Instalación | `uv sync` | `uv sync --extra ai` + Ollama + modelos del curso |

### Modo ligero

La web, igual que la demo:

```
uv run streamlit run streamlit_app.py
```

La API (en `http://localhost:8000/docs` tienes la documentación interactiva). Sin LLM, hay que decirle que use el modo ligero con la variable `CINEBOT_MODE`, o con un archivo `.env` que contenga `CINEBOT_MODE=light`:

```
# PowerShell
$env:CINEBOT_MODE = "light"
# macOS / Linux
export CINEBOT_MODE=light

uv run uvicorn cinebot.api:app
```

### Modo completo

1. Instala las dependencias de IA (PyTorch, Transformers, Sentence Transformers, Chroma y el cliente de Ollama):

   ```
   uv sync --extra ai
   ```

2. Instala [Ollama](https://ollama.com) y descarga el modelo:

   ```
   ollama pull llama3.2:3b
   ```

3. Prepara los modelos y el índice, que no están en el repositorio porque pesan mucho o se generan:
   - `models/posters.pt`: la red de los carteles, que entrenas en el nivel 6 del curso; los carteles de la ficha van en `data/posters/movies/<movie_id>.png`;
   - `models/sentiment/`: el modelo de sentimiento, que afinas en el nivel 7;
   - `index/`: el índice de Chroma con las fichas. Se crea con `uv run python index.py` (la primera vez descarga el modelo de *embeddings* de Hugging Face).

4. Arranca la API y, en otra terminal, la web conectada a ella:

   ```
   uv run uvicorn cinebot.api:app
   ```

   ```
   # PowerShell
   $env:CINEBOT_API = "http://localhost:8000"
   # macOS / Linux
   export CINEBOT_API=http://localhost:8000

   uv run streamlit run streamlit_app.py
   ```

También puedes chatear en la terminal con `uv run cinebot chat`, o usar el menú de tu colección con `uv run cinebot`. Las evaluaciones del asistente, de la visión y del lenguaje están en `evals/` y necesitan el modo completo: `uv run pytest evals`.

### Con Docker

`compose.yaml` levanta la API (en modo ligero) y una web que habla con ella:

```
docker compose up --build
```

La web queda en `http://localhost:8501` y la API en `http://localhost:8000`.

## Configuración

Las variables de entorno empiezan por `CINEBOT_` y también se pueden poner en un archivo `.env` (que nunca se sube a Git):

| Variable | Por defecto | Para qué |
|---|---|---|
| `CINEBOT_MODE` | `ollama` | `light` para responder en la API sin LLM |
| `CINEBOT_LOG_LEVEL` | `INFO` | Nivel de los registros |
| `CINEBOT_DATA_DIR`, `CINEBOT_MODELS_DIR` | `data/`, `models/` | Dónde están los datos y los modelos |
| `CINEBOT_API` | (sin definir) | URL de la API para la web; sin ella, la web usa el modo ligero |

CineBot no necesita ninguna clave ni cuenta: el LLM corre en tu equipo.

## Estructura

```
src/cinebot/
  models.py, storage.py, cli.py   la colección de películas y el menú de terminal
  data.py, stats.py               el catálogo y las estadísticas
  ml.py                           recomendador y modelos de scikit-learn
  vision.py                       el género de un cartel (PyTorch)
  nlp.py                          el sentimiento de las reseñas (Transformers)
  rag.py, tools.py, assistant.py  el asistente: RAG, herramientas y memoria
  light.py                        el modo ligero, sin LLM
  services.py, card.py            los modelos cargados una vez y la ficha completa
  api.py, config.py               la API (FastAPI) y la configuración
streamlit_app.py                  la web (la que se despliega en Streamlit Cloud)
app.py                            la web de la versión con Docker, que solo habla con la API
data/                             el catálogo sintético
models/                           los modelos pequeños de scikit-learn
tests/                            los tests (los que pasa el CI)
evals/                            las evaluaciones del modo completo
index.py, classify.py, ...        scripts de los episodios: crear el índice, clasificar reseñas, probar la API
Dockerfile, Dockerfile.web, compose.yaml
.github/workflows/ci.yml          ruff y pytest en cada push
```

## El curso

El material del curso (guiones, código de cada episodio y retos) está en [github.com/tiza2codigo/python-para-ia](https://github.com/tiza2codigo/python-para-ia).

## Licencia

Código: [MIT](LICENSE). Datos sintéticos de `data/`: [CC BY 4.0](data/LICENSE).

## Aviso

— Aviso —
- **Herramientas gratuitas:** todo lo que usamos en el curso (Python, VS Code, uv, Google Colab, Ollama, GitHub, Streamlit Community Cloud, etc.) era gratuito, o tenía un plan gratuito, en la fecha de grabación. Las condiciones, los límites y los precios los fija cada servicio y pueden cambiar. Compruébalos tú antes de registrarte o de dar una tarjeta. Si la das, configura una alerta o un límite de gasto.
- **Gastos:** evitar cargos que no quieras es responsabilidad tuya. No respondemos de los gastos que te cobre ningún servicio de terceros.
- **Sin afiliación:** no recibimos ninguna contraprestación, de ningún tipo, de los servicios, empresas, herramientas o modelos que aparecen, ni estamos afiliados a ellos. Los mostramos solo para facilitar el aprendizaje. Las marcas pertenecen a sus dueños.
- **Seguridad:** tus claves, tokens y contraseñas son solo tuyos. No los compartas, no los pegues en vídeos ni en comentarios y no los subas a repositorios públicos.
- **Uso responsable:** el contenido es educativo. El código se ofrece tal cual, sin garantías. Úsalo con criterio y bajo tu responsabilidad, y respeta las licencias y condiciones de uso de cada herramienta, modelo o conjunto de datos.
- **Datos y voces:** el catálogo de películas, las reseñas y los carteles del curso son sintéticos, inventados para aprender. Las voces de Ana y Leo están generadas con IA.

Voz femenina de los vídeos: modelo Piper es_ES-sharvard-medium, entrenado con el corpus Sharvard (University of Edinburgh DataShare, https://datashare.ed.ac.uk/handle/10283/574), licencia CC BY 3.0.

---

## English summary

CineBot is the movie assistant built throughout the video course **"Python for AI: from Zero to Expert"** on the **Chalk & Code** channel: a catalog of 5,000 movies, a recommender, scikit-learn models, a poster classifier (PyTorch), review sentiment (Transformers), a chat with a local LLM (Ollama) using RAG and tool calling, a FastAPI API and a Streamlit web app. The code and the data are in Spanish, as in the Spanish edition of the course.

**Public demo:** <https://cinebot-curso.streamlit.app> (light mode, no LLM).

All the data in this repository is **synthetic**: movies, directors, reviews, synopses and Leo's likes were made up for the course.

**Run it locally** with [uv](https://docs.astral.sh/uv/):

```
git clone https://github.com/tiza2codigo/cinebot.git
cd cinebot
uv sync
uv run pytest
uv run streamlit run streamlit_app.py
```

- **Light mode** (what the demo runs): no LLM and no PyTorch. The chat answers with rules over the catalog and the recommender, and review sentiment comes precomputed. For the API, set `CINEBOT_MODE=light` and run `uv run uvicorn cinebot.api:app`.
- **Full mode** (on your own computer): `uv sync --extra ai`, install [Ollama](https://ollama.com) and run `ollama pull llama3.2:3b`, add the models you train in the course (`models/posters.pt` in level 6, `models/sentiment/` in level 7), and build the Chroma index with `uv run python index.py`. Then start the API and run the web app with `CINEBOT_API=http://localhost:8000`.

CineBot needs no API keys or accounts. Course material: [github.com/tiza2codigo/python-para-ia](https://github.com/tiza2codigo/python-para-ia). License: code [MIT](LICENSE), synthetic data in `data/` [CC BY 4.0](data/LICENSE).

— Notice —
- **Free tools:** everything we use in this course (Python, VS Code, uv, Google Colab, Ollama, GitHub, Streamlit Community Cloud, etc.) was free, or had a free tier, at the time of recording. Each service sets its own terms, limits and prices, and these may change. Check them yourself before signing up or entering a card. If you do enter one, set a spending alert or limit.
- **Costs:** avoiding unwanted charges is your responsibility. We are not liable for charges from any third-party service.
- **No affiliation:** we receive no compensation of any kind from the services, companies, tools or models shown, and we are not affiliated with them. They are shown only to make learning easier. All trademarks belong to their owners.
- **Security:** your keys, tokens and passwords are yours alone. Don't share them, don't paste them into videos or comments, and don't upload them to public repositories.
- **Responsible use:** this content is educational. The code is provided as is, without warranty. Use it with judgement and at your own risk, and respect the licenses and terms of each tool, model or dataset.
- **Data and voices:** the course's movie catalog, reviews and posters are synthetic, made up for learning. Ana's and Leo's voices are AI-generated.

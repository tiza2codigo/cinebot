FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /bin/uv
WORKDIR /app

# 1. Las dependencias: cambian poco, van primero
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-default-groups --no-install-project

# 2. El código y sus datos: cambian a menudo, van después
COPY src ./src
COPY data/movies.csv data/leo_likes.csv data/review_sentiment.csv ./data/
COPY models/leo.joblib ./models/
RUN uv sync --locked --no-default-groups

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000
CMD ["uvicorn", "cinebot.api:app", "--host", "0.0.0.0", "--port", "8000"]

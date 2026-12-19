# syntax=docker/dockerfile:1
# Image de la recherche, pour Cloud Run : légère, sans Docling ni PyTorch.

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS build

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-default-groups --group serveur --no-install-project
COPY README.md ./
COPY src src
RUN uv sync --frozen --no-default-groups --group serveur --no-editable

FROM python:3.12-slim-bookworm

RUN useradd --create-home --uid 1000 app
WORKDIR /srv
COPY --from=build /srv/.venv /srv/.venv

ENV PATH="/srv/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

USER app
EXPOSE 8080
CMD ["sh", "-c", "exec uvicorn --factory bazar_connaissances.serveur.application:creer_application --host 0.0.0.0 --port ${PORT:-8080}"]

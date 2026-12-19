# syntax=docker/dockerfile:1
# Image de l'ingestion, pour Cloud Run. Construite par Cloud Build, étiquetée par commit.

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS build

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-default-groups --group pipeline --no-install-project
# Modèles de lecture des PDF : dans l'image, pour ne pas les télécharger à chaque démarrage.
RUN .venv/bin/docling-tools models download layout tableformer -o /srv/modeles
COPY README.md ./
COPY src src
RUN uv sync --frozen --no-default-groups --group pipeline --no-editable

FROM python:3.12-slim-bookworm

RUN useradd --create-home --uid 1000 app
WORKDIR /srv
COPY --from=build /srv/.venv /srv/.venv
COPY --from=build /srv/modeles /srv/modeles
COPY exceptions.toml ./
COPY eval/questions.toml eval/questions.toml

ENV PATH="/srv/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    DOCLING_ARTIFACTS_PATH=/srv/modeles

USER app
EXPOSE 8080
CMD ["sh", "-c", "exec uvicorn bazar_connaissances.pipeline.service:app --host 0.0.0.0 --port ${PORT:-8080}"]

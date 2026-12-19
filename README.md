# Bazar Connaissances

Base de connaissances (RAG) de Bazar Atlas : elle rend la politique de l'entreprise cherchable
par les agents, via un serveur MCP. Elle cherche ; elle ne raisonne pas et n'agit pas.

> En construction : changement OpenSpec `rag-politique`.

## Organisation

| Package (`src/bazar_connaissances/`) | Rôle |
|---|---|
| `pipeline` | Batch : construit un nouvel index, l'évalue, puis le rend actif |
| `serveur` | Service en ligne : expose la recherche aux agents par MCP |
| `commun` | Vectorisation et recherche, utilisées par les deux |

`pipeline` et `serveur` ne s'importent jamais l'un l'autre.

## Développer

Prérequis : [uv](https://docs.astral.sh/uv/).

```bash
uv sync                  # installe l'environnement
uv run ruff check .      # vérifie le code
uv run ruff format .     # le met en forme
uv run pytest            # lance les tests
```

## Lancer l'ingestion en local

Lit le dossier `corpus/`, calcule les vecteurs avec Gemini (Vertex AI) et range l'index dans le
dossier `index/`, ignoré par Git. Ni compte Qdrant ni Docker.

Prérequis : un projet GCP avec l'API Vertex AI activée, et un compte Google qui y a accès.

```bash
gcloud auth application-default login    # une seule fois
export PROJET_GCP=<id-du-projet>
uv run python -m bazar_connaissances.pipeline.lancement_local
```

Pour relancer, supprimer d'abord l'index précédent : `rm -r index`.

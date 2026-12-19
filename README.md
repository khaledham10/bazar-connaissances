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

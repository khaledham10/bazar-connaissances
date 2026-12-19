"""Ce qui sort du découpage."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Morceau:
    """Plus petite unité cherchable : un contenu et les titres qui le situent."""

    contexte: str
    contenu: str
    page: int | None = None

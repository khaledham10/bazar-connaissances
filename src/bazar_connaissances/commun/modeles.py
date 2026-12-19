"""Ce que la recherche renvoie."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Passage:
    """Morceau trouvé, avec de quoi le citer et juger de sa pertinence."""

    identifiant: str
    contexte: str
    texte: str
    chemin: str
    page: int | None
    visibilite: str
    priorite: int
    valide_du: date
    valide_au: date | None
    score: float

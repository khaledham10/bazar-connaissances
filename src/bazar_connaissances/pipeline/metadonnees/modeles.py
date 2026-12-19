"""Ce qu'on sait d'un document en plus de son texte : qui peut le voir, et quand il s'applique."""

from dataclasses import dataclass
from datetime import date


class MetadonneesIncompletes(Exception):
    """Une métadonnée obligatoire manque. Le document est rejeté, les autres continuent."""


@dataclass(frozen=True)
class Origine:
    """Ce que le dossier d'un document dit de lui. Priorité 1 : il prime sur tous les autres."""

    visibilite: str
    priorite: int


@dataclass(frozen=True)
class Periode:
    """Jours où un document s'applique, bornes comprises. Sans fin : toujours en vigueur."""

    debut: date
    fin: date | None = None


@dataclass(frozen=True)
class Metadonnees:
    """Tout ce qu'on sait d'un document. Sans période : une grille, datée ligne par ligne."""

    visibilite: str
    priorite: int
    periode: Periode | None

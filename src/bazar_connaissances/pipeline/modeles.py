"""Ce qui assemble plusieurs étapes : les morceaux prêts à vectoriser."""

from dataclasses import dataclass

from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.lecture.modeles import Rejet
from bazar_connaissances.pipeline.metadonnees.modeles import Periode


@dataclass(frozen=True)
class MorceauPret:
    """Morceau accompagné de son fichier d'origine et de ce qui permet de le filtrer."""

    morceau: Morceau
    chemin: str
    visibilite: str
    priorite: int
    periode: Periode


@dataclass(frozen=True)
class CorpusPret:
    """Résultat de la préparation : ce qui est prêt, en erreur, et écarté volontairement."""

    morceaux: tuple[MorceauPret, ...]
    rejets: tuple[Rejet, ...]
    ignores: tuple[str, ...]

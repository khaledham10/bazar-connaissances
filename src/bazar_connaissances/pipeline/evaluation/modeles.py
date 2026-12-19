"""Les questions d'évaluation, leurs résultats et le verdict."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

RAPPEL_MINIMAL = 0.9
MRR_MINIMAL = 0.8
PIEGES_SANS_ERREUR = frozenset({"version", "faq"})


@dataclass(frozen=True)
class Question:
    """Question et morceaux qui y répondent : en trouver un seul suffit."""

    texte: str
    date_commande: date
    piege: str
    attendus: frozenset[str]


@dataclass(frozen=True)
class Resultat:
    """Ce que la recherche a trouvé pour une question, du plus proche au plus éloigné."""

    question: Question
    trouves: tuple[str, ...]

    @property
    def rang(self) -> int | None:
        """Place du premier morceau attendu, à partir de 1."""
        for rang, identifiant in enumerate(self.trouves, start=1):
            if identifiant in self.question.attendus:
                return rang
        return None

    def est_trouve_parmi(self, premiers: int) -> bool:
        return self.rang is not None and self.rang <= premiers


@dataclass(frozen=True)
class Notes:
    """Rappel : part des questions trouvées. MRR : 1 si le bon est premier, 0,5 s'il est 2e…"""

    questions: int
    rappel_3: float
    rappel_10: float
    mrr: float


@dataclass(frozen=True)
class Evaluation:
    resultats: tuple[Resultat, ...]

    @property
    def notes(self) -> Notes:
        return _calculer_notes(self.resultats)

    @property
    def notes_par_piege(self) -> dict[str, Notes]:
        pieges = sorted({resultat.question.piege for resultat in self.resultats})
        return {
            piege: _calculer_notes([r for r in self.resultats if r.question.piege == piege])
            for piege in pieges
        }

    @property
    def est_reussie(self) -> bool:
        pieges_evites = all(
            notes.rappel_3 == 1
            for piege, notes in self.notes_par_piege.items()
            if piege in PIEGES_SANS_ERREUR
        )
        return (
            self.notes.rappel_3 >= RAPPEL_MINIMAL
            and self.notes.mrr >= MRR_MINIMAL
            and pieges_evites
        )


def _calculer_notes(resultats: Sequence[Resultat]) -> Notes:
    nombre = len(resultats)
    return Notes(
        questions=nombre,
        rappel_3=sum(resultat.est_trouve_parmi(3) for resultat in resultats) / nombre,
        rappel_10=sum(resultat.est_trouve_parmi(10) for resultat in resultats) / nombre,
        mrr=sum(1 / resultat.rang for resultat in resultats if resultat.rang) / nombre,
    )

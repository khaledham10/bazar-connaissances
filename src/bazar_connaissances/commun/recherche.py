"""Cherche dans l'index les passages de la politique qui répondent à une question."""

from datetime import date

from qdrant_client import QdrantClient
from qdrant_client.models import DatetimeRange, FieldCondition, Filter, ScoredPoint

from bazar_connaissances.commun.modeles import Passage
from bazar_connaissances.commun.reclassement import ReclasseurGemini
from bazar_connaissances.commun.reglages import PASSAGES_A_RECLASSER, VECTEUR_DENSE
from bazar_connaissances.commun.vectorisation import VectoriseurGemini


class RecherchePolitique:
    """Cherche dans une version de l'index, ou dans celle que désigne un alias."""

    def __init__(
        self,
        client: QdrantClient,
        vectoriseur: VectoriseurGemini,
        reclasseur: ReclasseurGemini,
        version: str,
    ) -> None:
        self._client = client
        self._vectoriseur = vectoriseur
        self._reclasseur = reclasseur
        self._version = version

    def chercher(self, question: str, date_commande: date, k: int = 5) -> list[Passage]:
        """Les `k` meilleurs passages, parmi ceux en vigueur à la date de la commande."""
        candidats = self._trouver_les_plus_proches(
            question, date_commande, nombre=max(k, PASSAGES_A_RECLASSER)
        )
        return self._reclasseur.reclasser(question, candidats)[:k]

    def _trouver_les_plus_proches(
        self, question: str, date_commande: date, nombre: int
    ) -> list[Passage]:
        reponse = self._client.query_points(
            self._version,
            query=list(self._vectoriseur.vectoriser_question(question)),
            using=VECTEUR_DENSE,
            query_filter=_filtrer_en_vigueur(date_commande),
            limit=nombre,
        )
        return [_creer_passage(point) for point in reponse.points]


def _filtrer_en_vigueur(jour: date) -> Filter:
    """Un morceau sans date de fin n'est jamais exclu par `must_not` : il est toujours valable."""
    return Filter(
        must=[FieldCondition(key="valide_du", range=DatetimeRange(lte=jour))],
        must_not=[FieldCondition(key="valide_au", range=DatetimeRange(lt=jour))],
    )


def _creer_passage(point: ScoredPoint) -> Passage:
    champs = point.payload
    fin = champs["valide_au"]
    return Passage(
        identifiant=champs["identifiant"],
        contexte=champs["contexte"],
        texte=champs["texte"],
        chemin=champs["chemin"],
        page=champs["page"],
        visibilite=champs["visibilite"],
        priorite=champs["priorite"],
        valide_du=date.fromisoformat(champs["valide_du"]),
        valide_au=date.fromisoformat(fin) if fin else None,
        score=point.score,
    )

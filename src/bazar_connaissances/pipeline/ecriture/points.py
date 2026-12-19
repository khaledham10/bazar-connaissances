"""Schéma d'un point Qdrant : ce qui est rangé dans l'index pour chaque morceau."""

from collections.abc import Sequence
from uuid import NAMESPACE_URL, uuid5

from qdrant_client.models import PointStruct

from bazar_connaissances.commun.reglages import VECTEUR_DENSE
from bazar_connaissances.pipeline.modeles import MorceauPret


def creer_point(pret: MorceauPret, vecteur: Sequence[float]) -> PointStruct:
    """Qdrant exige un UUID : le même identifiant donne toujours le même."""
    morceau = pret.morceau
    fin = pret.periode.fin
    return PointStruct(
        id=str(uuid5(NAMESPACE_URL, morceau.identifiant)),
        vector={VECTEUR_DENSE: list(vecteur)},
        payload={
            "identifiant": morceau.identifiant,
            "contexte": morceau.contexte,
            "texte": morceau.texte,
            "empreinte": morceau.empreinte,
            "page": morceau.page,
            "chemin": pret.chemin,
            "visibilite": pret.visibilite,
            "priorite": pret.priorite,
            "valide_du": pret.periode.debut.isoformat(),
            "valide_au": fin.isoformat() if fin else None,
        },
    )

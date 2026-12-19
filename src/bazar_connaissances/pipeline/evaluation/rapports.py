"""Écrit le rapport d'évaluation de chaque version de l'index."""

import json
from dataclasses import asdict

from google.cloud import storage

from bazar_connaissances.pipeline.evaluation.modeles import Evaluation, Resultat


class RapportsBucket:
    """Un fichier par version : le compte de l'ingestion peut en ajouter, pas les modifier."""

    def __init__(self, bucket: storage.Bucket) -> None:
        self._bucket = bucket

    def enregistrer(self, version: str, evaluation: Evaluation) -> str:
        """Rend l'adresse du rapport."""
        chemin = f"rapports/{version}.json"
        contenu = json.dumps(decrire_evaluation(version, evaluation), ensure_ascii=False, indent=2)
        self._bucket.blob(chemin).upload_from_string(contenu, content_type="application/json")
        return f"gs://{self._bucket.name}/{chemin}"


def decrire_evaluation(version: str, evaluation: Evaluation) -> dict:
    """Les questions ratées sont celles dont aucun attendu n'est dans les 3 premiers."""
    return {
        "version": version,
        "reussie": evaluation.est_reussie,
        "notes": asdict(evaluation.notes),
        "notes_par_piege": {
            piege: asdict(notes) for piege, notes in evaluation.notes_par_piege.items()
        },
        "ratees": [
            _decrire_resultat(resultat)
            for resultat in evaluation.resultats
            if not resultat.est_trouve_parmi(3)
        ],
    }


def _decrire_resultat(resultat: Resultat) -> dict:
    return {
        "question": resultat.question.texte,
        "date_commande": resultat.question.date_commande.isoformat(),
        "piege": resultat.question.piege,
        "rang": resultat.rang,
        "attendus": sorted(resultat.question.attendus),
        "trouves": resultat.trouves,
    }

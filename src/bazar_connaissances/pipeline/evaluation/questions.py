"""Lit les questions d'évaluation et leur corrigé."""

import tomllib
from pathlib import Path

from bazar_connaissances.pipeline.evaluation.modeles import Question


def lire_questions(fichier: Path) -> tuple[Question, ...]:
    """Écarte les questions sans réponse dans le corpus : aucune recherche ne peut les réussir."""
    contenu = tomllib.loads(fichier.read_text(encoding="utf-8"))
    questions = tuple(
        Question(
            texte=champs["question"],
            date_commande=champs["date_commande"],
            piege=champs["piege"],
            attendus=frozenset(champs["attendus"]),
        )
        for champs in contenu["questions"]
        if champs["attendus"]
    )
    if not questions:
        raise ValueError(f"{fichier.name} : aucune question à noter")
    return questions

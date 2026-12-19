"""Pose les questions d'évaluation à la recherche et retient ce qu'elle trouve."""

from collections.abc import Sequence

from bazar_connaissances.commun.recherche import RecherchePolitique
from bazar_connaissances.pipeline.evaluation.modeles import Evaluation, Question, Resultat

PASSAGES_DEMANDES = 10


def evaluer_recherche(recherche: RecherchePolitique, questions: Sequence[Question]) -> Evaluation:
    return Evaluation(tuple(_poser_question(recherche, question) for question in questions))


def _poser_question(recherche: RecherchePolitique, question: Question) -> Resultat:
    passages = recherche.chercher(question.texte, question.date_commande, k=PASSAGES_DEMANDES)
    return Resultat(question, trouves=tuple(passage.identifiant for passage in passages))

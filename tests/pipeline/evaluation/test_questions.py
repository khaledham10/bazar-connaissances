from datetime import date
from pathlib import Path

import pytest

from bazar_connaissances.pipeline.evaluation.modeles import Question
from bazar_connaissances.pipeline.evaluation.questions import lire_questions

SANS_REPONSE = """
[[questions]]
question = "En plusieurs fois ?"
date_commande = 2026-08-12
piege = "aucun"
attendus = []
"""


def test_lire_questions_ecarte_celles_que_le_corpus_ne_couvre_pas(tmp_path):
    fichier = tmp_path / "questions.toml"
    fichier.write_text(
        SANS_REPONSE
        + """
[[questions]]
question = "Que dit REM-2 ?"
date_commande = 2026-03-05
piege = "code"
attendus = ["REM-2@cgv-remboursements-v1"]
""",
        encoding="utf-8",
    )

    assert lire_questions(fichier) == (
        Question(
            "Que dit REM-2 ?", date(2026, 3, 5), "code", frozenset({"REM-2@cgv-remboursements-v1"})
        ),
    )


def test_lire_questions_refuse_un_fichier_sans_question_a_noter(tmp_path):
    fichier = tmp_path / "questions.toml"
    fichier.write_text(SANS_REPONSE, encoding="utf-8")

    with pytest.raises(ValueError, match="aucune question"):
        lire_questions(fichier)


def test_le_vrai_fichier_contient_les_pieges_bloquants():
    questions = lire_questions(Path("eval/questions.toml"))

    assert {"version", "faq"} <= {question.piege for question in questions}

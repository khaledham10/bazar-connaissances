from datetime import date

import pytest

from bazar_connaissances.pipeline.evaluation.modeles import Evaluation, Notes, Question, Resultat


def resultat(rang: int | None, piege: str = "aucun") -> Resultat:
    """Le morceau attendu est au rang donné, parmi dix."""
    trouves = [f"autre-{place}" for place in range(1, 11)]
    if rang is not None:
        trouves[rang - 1] = "REM-4"
    return Resultat(
        Question("?", date(2026, 3, 1), piege, frozenset({"REM-4", "RET-7"})), tuple(trouves)
    )


def test_le_rang_est_celui_du_premier_attendu():
    question = Question("?", date(2026, 3, 1), "aucun", frozenset({"REM-4", "RET-7"}))

    assert Resultat(question, ("LIV-1", "RET-7", "REM-4")).rang == 2
    assert Resultat(question, ("LIV-1",)).rang is None


def test_les_notes_comptent_les_questions_trouvees_et_leur_rang():
    evaluation = Evaluation((resultat(1), resultat(2), resultat(4), resultat(None)))

    assert evaluation.notes == Notes(
        questions=4, rappel_3=0.5, rappel_10=0.75, mrr=pytest.approx((1 + 1 / 2 + 1 / 4) / 4)
    )


def test_les_notes_sont_separees_par_piege():
    notes = Evaluation((resultat(1, "version"), resultat(None, "code"))).notes_par_piege

    assert {piege: note.rappel_3 for piege, note in notes.items()} == {"version": 1, "code": 0}


@pytest.mark.parametrize(
    ("resultats", "reussie"),
    [
        ([resultat(1)] * 9 + [resultat(None)], True),
        ([resultat(1)] * 8 + [resultat(None)] * 2, False),
        ([resultat(2)] * 10, False),
        ([resultat(1)] * 19 + [resultat(None, "version")], False),
        ([resultat(1)] * 19 + [resultat(None, "faq")], False),
    ],
    ids=["seuils atteints", "rappel trop bas", "MRR trop bas", "piège version", "piège FAQ"],
)
def test_l_evaluation_exige_le_rappel_le_mrr_et_aucun_piege_rate(resultats, reussie):
    assert Evaluation(tuple(resultats)).est_reussie is reussie

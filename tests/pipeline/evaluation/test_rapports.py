import json
from datetime import date

from bazar_connaissances.pipeline.evaluation.modeles import Evaluation, Question, Resultat
from bazar_connaissances.pipeline.evaluation.rapports import RapportsBucket


class BucketSimule:
    name = "evaluation"

    def blob(self, chemin):
        self.chemin = chemin
        return self

    def upload_from_string(self, contenu, content_type):
        self.contenu = contenu
        self.type = content_type


def test_enregistrer_ecrit_les_notes_et_les_questions_ratees():
    bucket = BucketSimule()
    question = Question("Remboursée quand ?", date(2026, 3, 1), "version", frozenset({"REM-4"}))
    evaluation = Evaluation((Resultat(question, ("REM-4",)), Resultat(question, ("LIV-1",))))

    adresse = RapportsBucket(bucket).enregistrer("politique_1", evaluation)

    notes = {"questions": 2, "rappel_3": 0.5, "rappel_10": 0.5, "mrr": 0.5}
    assert adresse == "gs://evaluation/rapports/politique_1.json"
    assert (bucket.chemin, bucket.type) == ("rapports/politique_1.json", "application/json")
    assert json.loads(bucket.contenu) == {
        "version": "politique_1",
        "reussie": False,
        "notes": notes,
        "notes_par_piege": {"version": notes},
        "ratees": [
            {
                "question": "Remboursée quand ?",
                "date_commande": "2026-03-01",
                "piege": "version",
                "rang": None,
                "attendus": ["REM-4"],
                "trouves": ["LIV-1"],
            }
        ],
    }

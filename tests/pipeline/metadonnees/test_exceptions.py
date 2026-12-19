from pathlib import Path

import pytest

from bazar_connaissances.pipeline.metadonnees.exceptions import lire_documents_perimes

RACINE = Path(__file__).parents[3]


@pytest.fixture
def fichier(tmp_path):
    return tmp_path / "exceptions.toml"


@pytest.mark.parametrize(
    ("contenu", "attendus"),
    [
        ('perimes = ["faq/v1.html", "faq/v0.html"]', {"faq/v1.html", "faq/v0.html"}),
        ("perimes = []", set()),
    ],
)
def test_lire_documents_perimes(fichier, contenu, attendus):
    fichier.write_text(contenu, encoding="utf-8")

    assert lire_documents_perimes(fichier) == attendus


@pytest.mark.parametrize(
    "contenu",
    [
        pytest.param('perime = ["faq/v1.html"]', id="clé mal écrite"),
        pytest.param("", id="fichier vide"),
        pytest.param('perimes = "faq/v1.html"', id="texte au lieu d'une liste"),
        pytest.param("perimes = [1]", id="nombre dans la liste"),
        pytest.param('perimes = ["faq/v1.html"', id="TOML invalide"),
    ],
)
def test_lire_documents_perimes_refuse_un_fichier_mal_ecrit(fichier, contenu):
    fichier.write_text(contenu, encoding="utf-8")

    with pytest.raises(ValueError):
        lire_documents_perimes(fichier)


def test_les_documents_perimes_du_projet_existent():
    for chemin in lire_documents_perimes(RACINE / "exceptions.toml"):
        assert (RACINE / "corpus" / chemin).is_file()

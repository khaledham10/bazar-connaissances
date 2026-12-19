from bazar_connaissances.pipeline.lecture.modeles import FichierSource
from bazar_connaissances.pipeline.lecture.source import SourceBucket, SourceDossier


def test_source_dossier_rend_les_fichiers_tries_sans_les_fichiers_caches(tmp_path):
    (tmp_path / "public").mkdir()
    (tmp_path / "public" / "faq.html").write_bytes(b"faq")
    (tmp_path / "grille.csv").write_bytes(b"grille")
    (tmp_path / ".DS_Store").write_bytes(b"")

    assert list(SourceDossier(tmp_path).lire_fichiers()) == [
        FichierSource("grille.csv", b"grille"),
        FichierSource("public/faq.html", b"faq"),
    ]


class FauxBlob:
    def __init__(self, name, contenu=b""):
        self.name = name
        self._contenu = contenu

    def download_as_bytes(self):
        return self._contenu


class FauxBucket:
    """Imite les deux appels à Cloud Storage dont `SourceBucket` a besoin."""

    def __init__(self, *blobs):
        self._blobs = blobs

    def list_blobs(self):
        return iter(self._blobs)


def test_source_bucket_rend_les_fichiers_sans_les_dossiers_ni_les_fichiers_caches():
    bucket = FauxBucket(
        FauxBlob("grille.csv", b"grille"),
        FauxBlob("public/"),
        FauxBlob("public/.DS_Store"),
        FauxBlob("public/faq.html", b"faq"),
    )

    assert list(SourceBucket(bucket).lire_fichiers()) == [
        FichierSource("grille.csv", b"grille"),
        FichierSource("public/faq.html", b"faq"),
    ]

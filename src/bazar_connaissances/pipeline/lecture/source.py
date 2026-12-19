"""D'où viennent les fichiers du corpus. La suite ne connaît que `SourceCorpus`."""

from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import Protocol

from google.cloud import storage

from bazar_connaissances.pipeline.lecture.modeles import FichierSource


class SourceCorpus(Protocol):
    """Endroit où se trouvent les fichiers du corpus."""

    def lire_fichiers(self) -> Iterator[FichierSource]: ...


class SourceDossier:
    """Corpus rangé dans un dossier local, pour le développement et les tests."""

    def __init__(self, racine: Path) -> None:
        self._racine = racine

    def lire_fichiers(self) -> Iterator[FichierSource]:
        for chemin in sorted(self._racine.rglob("*")):
            if chemin.is_file() and not chemin.name.startswith("."):
                yield FichierSource(
                    chemin=chemin.relative_to(self._racine).as_posix(),
                    contenu=chemin.read_bytes(),
                )


class SourceBucket:
    """Corpus rangé dans un bucket Cloud Storage, pour la production."""

    def __init__(self, bucket: storage.Bucket) -> None:
        self._bucket = bucket

    def lire_fichiers(self) -> Iterator[FichierSource]:
        for blob in self._bucket.list_blobs():
            est_un_dossier = blob.name.endswith("/")
            if not est_un_dossier and not PurePosixPath(blob.name).name.startswith("."):
                yield FichierSource(chemin=blob.name, contenu=blob.download_as_bytes())

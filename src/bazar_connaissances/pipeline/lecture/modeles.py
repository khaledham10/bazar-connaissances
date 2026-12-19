"""Ce qui entre dans la lecture (FichierSource) et ce qui en sort (DocumentLu)."""

from collections.abc import Mapping
from dataclasses import dataclass


class LectureImpossible(Exception):
    """Un fichier ne peut pas être lu. Il est rejeté, les autres continuent."""


@dataclass(frozen=True)
class FichierSource:
    """Fichier brut du corpus. Son chemin dans le corpus est son identité."""

    chemin: str
    contenu: bytes


@dataclass(frozen=True)
class Titre:
    """Titre de section : un nouveau sujet commence ici."""

    texte: str
    page: int | None = None


@dataclass(frozen=True)
class Texte:
    """Paragraphe ou élément de liste."""

    texte: str
    page: int | None = None


@dataclass(frozen=True)
class LigneTableau:
    """Ligne de tableau, chaque valeur étant reliée à son en-tête de colonne."""

    cellules: Mapping[str, str]
    page: int | None = None


type Bloc = Titre | Texte | LigneTableau


@dataclass(frozen=True)
class NoteBasDePage:
    """Note encore en bas de sa page. Elle devient un Texte une fois replacée."""

    texte: str
    page: int | None = None


@dataclass(frozen=True)
class DocumentLu:
    """Contenu d'un fichier, sans bruit, quel que soit son format d'origine."""

    chemin: str
    titre: str
    blocs: tuple[Bloc, ...]


@dataclass(frozen=True)
class Rejet:
    """Fichier qui n'a pas pu être lu, et pourquoi."""

    chemin: str
    raison: str


@dataclass(frozen=True)
class CorpusLu:
    """Résultat de la lecture de tout le corpus."""

    documents: tuple[DocumentLu, ...]
    rejets: tuple[Rejet, ...]

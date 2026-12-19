"""Donne à chaque morceau un nom unique, le même à chaque passage si le document n'a pas changé."""

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import replace
from pathlib import PurePosixPath

from bazar_connaissances.pipeline.decoupage.modeles import Morceau


def nommer_section(titre: str, chemin: str) -> str:
    """« REM-4 · Délai d'émission » → « REM-4@cgv-remboursements-v2 »."""
    regle = re.match(r"[A-Z]{3}-\d+", titre)
    nom = regle[0] if regle else _simplifier_titre(titre)
    return f"{nom}@{_nommer_document(chemin)}"


def numeroter_doublons(morceaux: Iterable[Morceau]) -> Iterator[Morceau]:
    """Les morceaux d'une même section portent le même nom : le deuxième devient « …#2 »."""
    vus: Counter[str] = Counter()
    for morceau in morceaux:
        vus[morceau.identifiant] += 1
        rang = vus[morceau.identifiant]
        yield (
            morceau if rang == 1 else replace(morceau, identifiant=f"{morceau.identifiant}#{rang}")
        )


def _simplifier_titre(titre: str) -> str:
    """« 2. Quand ouvrir une enquête » → « quand-ouvrir-une-enquete »."""
    sans_numero = re.sub(r"^\d+\.\s*", "", titre.lower())
    lettres = unicodedata.normalize("NFKD", sans_numero)
    sans_accents = "".join(lettre for lettre in lettres if not unicodedata.combining(lettre))
    return re.sub(r"[^a-z0-9]+", "-", sans_accents).strip("-")


def _nommer_document(chemin: str) -> str:
    """« public/cgv/remboursements-v2.html » → « cgv-remboursements-v2 »."""
    fichier = PurePosixPath(chemin)
    return f"{fichier.parent.name}-{fichier.stem}"

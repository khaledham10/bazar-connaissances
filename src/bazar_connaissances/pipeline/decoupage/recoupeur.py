"""Recoupe les morceaux trop longs, sans jamais couper une phrase."""

import re
from collections.abc import Iterator
from dataclasses import replace

from bazar_connaissances.pipeline.decoupage.modeles import Morceau

# Estimation : seul Gemini connaît le compte exact, mais sa limite (2 048 tokens) est loin.
CARACTERES_PAR_TOKEN = 4
TAILLE_MAX = 400 * CARACTERES_PAR_TOKEN
CHEVAUCHEMENT = 50 * CARACTERES_PAR_TOKEN


def recouper_si_trop_long(morceau: Morceau) -> Iterator[Morceau]:
    """Chaque partie répète la fin de la précédente, pour se comprendre seule."""
    phrases: list[str] = []
    for phrase in _separer_en_phrases(morceau.contenu):
        if phrases and len("".join([*phrases, phrase])) > TAILLE_MAX:
            yield _creer_partie(morceau, phrases)
            phrases = _garder_dernieres_phrases(phrases)
        phrases.append(phrase)
    yield _creer_partie(morceau, phrases)


def _creer_partie(morceau: Morceau, phrases: list[str]) -> Morceau:
    return replace(morceau, contenu="".join(phrases).strip())


def _separer_en_phrases(contenu: str) -> list[str]:
    """Chaque phrase garde l'espace ou le retour à la ligne qui la suit."""
    return re.split(r"(?<=[.!?]\s)|(?<=\n)", contenu)


def _garder_dernieres_phrases(phrases: list[str]) -> list[str]:
    gardees: list[str] = []
    for phrase in reversed(phrases):
        if len("".join([phrase, *gardees])) > CHEVAUCHEMENT:
            break
        gardees.insert(0, phrase)
    return gardees

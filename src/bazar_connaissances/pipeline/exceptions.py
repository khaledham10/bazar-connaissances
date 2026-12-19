"""Lit la liste, tenue à la main, des documents périmés que l'ingestion doit ignorer."""

import tomllib
from pathlib import Path


def lire_documents_perimes(fichier: Path) -> frozenset[str]:
    """Une faute de frappe lève ValueError : sans cela, un document périmé serait indexé."""
    contenu = tomllib.loads(fichier.read_text(encoding="utf-8"))
    if set(contenu) != {"perimes"}:
        raise ValueError(f"{fichier.name} : seule clé attendue « perimes », lu {sorted(contenu)}")

    chemins = contenu["perimes"]
    if not isinstance(chemins, list) or not all(isinstance(chemin, str) for chemin in chemins):
        raise ValueError(f"{fichier.name} : « perimes » doit être une liste de chemins")
    return frozenset(chemins)

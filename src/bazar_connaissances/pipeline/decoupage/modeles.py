"""Ce qui sort du découpage."""

from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class Morceau:
    """Plus petite unité cherchable : un contenu et les titres qui le situent."""

    identifiant: str
    contexte: str
    contenu: str
    page: int | None = None

    @property
    def texte(self) -> str:
        """Ce qui est vectorisé, puis rendu à l'agent."""
        return f"{self.contexte}\n{self.contenu}"

    @property
    def empreinte(self) -> str:
        """Signature du texte : elle ne change que s'il change."""
        return f"sha256:{sha256(self.texte.encode()).hexdigest()}"

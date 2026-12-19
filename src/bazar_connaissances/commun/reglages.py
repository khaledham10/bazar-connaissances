"""Réglages du RAG. Le serveur doit utiliser le même modèle et la même taille que la pipeline."""

MODELE_EMBEDDING = "gemini-embedding-001"
DIMENSIONS = 768
VECTEUR_DENSE = "dense"
APPELS_SIMULTANES = 10

# Estimation : seul Gemini connaît le compte exact, mais sa limite (2 048 tokens) est loin.
CARACTERES_PAR_TOKEN = 4
TAILLE_MAX = 400 * CARACTERES_PAR_TOKEN
CHEVAUCHEMENT = 50 * CARACTERES_PAR_TOKEN

# Nom lu par les agents : il désigne la version de l'index en service.
ALIAS_COURANT = "politique_courant"

# Reclassement : un LLM relit les premiers passages trouvés et les note.
MODELE_RECLASSEMENT = "gemini-2.5-flash"
PASSAGES_A_RECLASSER = 10

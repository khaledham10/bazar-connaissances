# Proposal

## Besoin

Les agents spécialistes du jalon 4 doivent répondre selon la politique de l'entreprise, qui
n'existe nulle part sous forme cherchable. On monte un RAG à la main, avec un corpus aux vraies
contraintes d'entreprise, pour apprendre chaque brique et la mesurer.

## Ce qui change

- Corpus réaliste écrit par un autre modèle Claude : CGV (2 versions), FAQ (dont une périmée), procédures internes et grille, PDF mis en page comme en entreprise.
- Corpus dans un bucket (`public/` en HTML exporté de CMS, `interne/`) ; ingestion par `POST /ingestions`, comme l'agent.
- Métadonnées déduites, découpage par structure, index versionné ; chaque passage journalisé et mesuré.
- Recherche hybride dans Qdrant (pré-filtre, sens + mots, fusion RRF), puis reranking par LLM.
- Serveur MCP privé, outil unique `chercher_politique(question, date_commande, k)`.
- Golden set noté par le code ; l'index ne bascule que si l'évaluation réussit.

## Hors périmètre

- Raisonnement, choix de la règle, actions : rôle de l'agent (`bazar-agent`, change `agent-paiement`).
- Juge de fidélité de la réponse : dans `agent-paiement`.
- Multilingue, métadonnées de gouvernance, mises à jour incrémentales, dépôt GitHub (sur demande).

## Capabilities

- Nouvelles : `ingestion-corpus`, `recherche-politique`, `evaluation-recherche`.

## Impact

- Nouveau dépôt `bazar-connaissances` ; `bazar-atlas-legal` inchangé (confidentialité seule).
- Qdrant Cloud (offre gratuite) : index ; clé dans Secret Manager, saisie par l'utilisateur.
- GCP : buckets (corpus, rapports), Cloud Run (ingestion, MCP), Cloud Scheduler, Firestore (registre), Vertex AI.

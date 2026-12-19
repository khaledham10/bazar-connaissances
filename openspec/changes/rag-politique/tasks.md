# Tâches

## 1. Socle et corpus

- [x] 1.1 Projet uv unique (packages pipeline, serveur, commun), ruff, pytest, README — `uv run pytest` passe
- [x] 1.2 Cahier des charges du corpus (faits back-office, pièges, formats) — relu par l'utilisateur
- [ ] 1.3 Corpus par un sous-agent Sonnet (CGV, FAQ v1/v2 en HTML de CMS, procédures, grille, PDF WeasyPrint) — déposé au bucket
- [ ] 1.4 Golden set : ~60 questions écrites sans voir le corpus, puis annotées — chaque identifiant attendu existe

## 2. Ingestion

- [ ] 2.1 Connecteur bucket, lecture Docling de chaque format, bruit de gabarit retiré — tests par format, RG-I8
- [ ] 2.2 Métadonnées déduites, fichier d'exceptions, rejet des documents incomplets — tests RG-I1 à RG-I4
- [ ] 2.3 Découpage par structure, contexte en préfixe, identifiants stables — tests RG-I5, RG-I6
- [ ] 2.4 Embeddings, vecteurs creux, collection Qdrant versionnée et alias — essai réel, payload correct

## 3. Recherche et évaluation

- [ ] 3.1 Tokenisation, requête hybride Qdrant (pré-filtre par date, dense + creux, RRF) — tests RG-R1, RG-R2
- [ ] 3.2 Reranking Gemini Flash en sortie structurée — test avec LLM simulé, RG-R3
- [ ] 3.3 Évaluation par étape et par piège, verdict, rapport — tests RG-E1 à RG-E4, premier rapport réel

## 4. Service et pipeline

- [ ] 4.1 Serveur MCP FastMCP, contrôle du modèle, traces LangSmith — tests RG-R4, RG-R6, RG-R7
- [ ] 4.2 Terraform : buckets, comptes, Secret Manager, 2 Cloud Run privés, Scheduler ; cluster Qdrant par l'utilisateur — appel refusé sans identité
- [ ] 4.3 Reprise des documents rejetés, contrôles avant bascule — tests RG-I10, RG-I11
- [ ] 4.4 Service `POST /ingestions` : étapes, journaux, registre, bascule ; Scheduler et Cloud Build — test RG-I9, échec simulé

## Suite du workflow

- `sync-architecture`, archive, création du dépôt GitHub sur demande.
- Change `agent-paiement` (bazar-agent) : brancher le client MCP.

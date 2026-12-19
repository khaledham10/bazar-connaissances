# Bazar Connaissances

**Base de connaissances (RAG)** de Bazar Atlas : elle ingère la politique de l'entreprise
(conditions publiques, procédures internes, FAQ) et la rend cherchable par les agents via un
serveur MCP. Elle ne fait que chercher : elle ne raisonne pas et n'agit pas.

Dépôts voisins : `../bazar-agent` (agent de réclamation, consommateur du MCP),
`../bazar-atlas-legal` (site public : conditions générales, FAQ), `../bazar-atlas`
(back-office), `../architecture` (schéma global). Feuille de route : `../plan-projet.md`.

RAG monté à la main pour apprendre : pas de service RAG géré (RAG Engine, Vector Search).

Tout le reste (périmètre, stack, déploiement) est défini au fil des changements OpenSpec.
Ne rien supposer qui n'ait pas été décidé dans un changement validé.

## Validation avant tout code

**N'écris, ne modifie et ne supprime aucun code sans la validation explicite de l'utilisateur.**

1. Présente d'abord ce que tu vas faire : fichiers touchés, rôle de chacun, choix importants et
   extrait du code clé.
2. Attends son accord. Une question, une remarque ou un silence n'est pas un accord.
3. Fais seulement ce qui a été validé. Tout ajout ou changement de plan repasse par l'étape 1.

Cela vaut aussi pour les tests, les dépendances, la configuration et les corrections de bugs.
Lire le code et lancer les tests ou le linter reste libre.

## Façon de travailler : OpenSpec

- `openspec/specs/` : comportement actuel (source de vérité).
- `openspec/changes/<nom>/` : changement en cours (proposal, design, tasks, deltas de specs).
- `openspec/changes/archive/` : changements terminés.
- `openspec/schemas/bazar/` : schéma custom (besoin → specs → conception Mermaid → tâches),
  concis (skill `specs-concises`). Activé dans `openspec/config.yaml`.

Cycle d'un changement :

1. L'utilisateur décrit ce qu'il faut faire. **Explore** (optionnel) : challenger avec le
   skill `grilling`, **une question à la fois**, avec recommandation, jusqu'à ce que
   l'utilisateur confirme la compréhension partagée.
2. **Propose** : si le besoin n'a pas été challengé, `grilling` d'abord ; puis rédiger le
   changement et le faire relire.
3. **Apply** : implémenter seulement après validation, en suivant `tasks.md`. Toutes les
   tâches faites → skill `sync-architecture` (`../architecture/README.md`).
4. **Archive** : fusionner les deltas dans `openspec/specs/`.

## Règles pour l'agent de code

- L'utilisateur dit ce qu'il faut faire, l'agent le fait. Pas d'initiative hors périmètre.
- Aucun code hors d'un changement OpenSpec validé.
- Artefacts OpenSpec et documentation **en français**. Titres structurels OpenSpec et
  mots-clés SHALL/MUST en anglais.
- Ne pas committer ni pousser sans demande explicite.
- Qualité du code : skills `clean-code` et `solid` à toute conception, implémentation et revue.
- Secrets : jamais dans la conversation, le code, les journaux ni le dépôt.

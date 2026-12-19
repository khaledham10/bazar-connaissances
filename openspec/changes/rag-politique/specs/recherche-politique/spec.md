## Purpose

Retrouver les passages de la politique qui répondent à une question, en vigueur à une date
donnée, et les exposer aux agents sans jamais raisonner ni agir.

| RG | Règle | Scénarios |
|---|---|---|
| RG-R1 | Seuls les morceaux en vigueur à `date_commande` et non périmés sont candidats, filtrés avant toute recherche. | Version selon la date |
| RG-R2 | Classement hybride : similarité de sens et pertinence par mots (type BM25), fusionnées par RRF. | Identifiant exact, Paraphrase |
| RG-R3 | Les 10 premiers candidats (réglable) sont reclassés par un LLM ; les `k` premiers (défaut 5) sont renvoyés. | Paraphrase |
| RG-R4 | Chaque passage renvoyé porte identifiant, titre, texte, source, visibilité, priorité, période d'effet et score. | Métadonnées renvoyées |
| RG-R5 | L'outil est en lecture seule, accessible seulement au compte de service de l'agent. | Appel non autorisé |
| RG-R6 | Le service refuse de répondre si son modèle d'embedding diffère de celui de l'index actif. | Modèle différent |
| RG-R7 | Chaque recherche est tracée (question, filtres, classements par étape, résultat). | Métadonnées renvoyées |

## ADDED Requirements

### Requirement: Recherche filtrée

L'outil `chercher_politique(question, date_commande, k)` SHALL renvoyer les `k` passages les
plus pertinents parmi ceux en vigueur à `date_commande` (RG-R1, RG-R2, RG-R3).

#### Scenario: Version selon la date
- **WHEN** on cherche le délai de remboursement pour une commande antérieure à la v2 des CGV
- **THEN** la règle v1 est renvoyée et jamais la v2

#### Scenario: Paraphrase
- **WHEN** la question est « on m'a pris deux fois les sous »
- **THEN** la règle du double prélèvement est dans les 3 premiers

#### Scenario: Identifiant exact
- **WHEN** la question cite « REM-7 »
- **THEN** la règle REM-7 est première

### Requirement: Passages exploitables

Chaque passage SHALL porter ses métadonnées, et chaque recherche MUST être tracée (RG-R4, RG-R7).

#### Scenario: Métadonnées renvoyées
- **WHEN** une procédure interne est renvoyée
- **THEN** elle porte la visibilité `interne`, sa priorité et son identifiant, et la trace de la recherche existe

### Requirement: Accès et cohérence

Le service SHALL n'accepter que le compte de l'agent et MUST refuser de chercher avec un modèle
d'embedding différent de celui de l'index (RG-R5, RG-R6).

#### Scenario: Appel non autorisé
- **WHEN** un appel arrive sans l'identité du compte de l'agent
- **THEN** il est refusé sans recherche

#### Scenario: Modèle différent
- **WHEN** l'index actif a été construit avec un autre modèle
- **THEN** le service refuse de répondre et l'erreur nomme les deux modèles

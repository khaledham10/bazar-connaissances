## Purpose

Mesurer la recherche sur un golden set annoté, à chaque étape, et bloquer tout index qui la
dégrade.

| RG | Règle | Scénarios |
|---|---|---|
| RG-E1 | Golden set d'environ 60 questions écrites sans voir le corpus, puis annotées avec les identifiants attendus et une `date_commande`. | Notation par le code |
| RG-E2 | Notation par le code, sans LLM : rappel@3, rappel@10 avant reranking, MRR. | Notation par le code |
| RG-E3 | Mesure à chaque étape : sens seul, mots seuls, hybride, hybride + reranking. | Rapport par étape |
| RG-E4 | Réussie si rappel@3 ≥ 90 %, MRR ≥ 0,8, et 100 % sur les pièges de version et de FAQ périmée. | Piège raté |

## ADDED Requirements

### Requirement: Évaluation de la recherche

L'évaluation SHALL rejouer le golden set sur un index et le noter par le code, par étape et par
piège (RG-E1, RG-E2, RG-E3).

#### Scenario: Notation par le code
- **WHEN** la règle attendue est 2e des résultats
- **THEN** le cas compte au rappel@3 et vaut 0,5 au MRR

#### Scenario: Rapport par étape
- **WHEN** l'évaluation se termine
- **THEN** le rapport donne rappel@3, rappel@10 et MRR pour chaque étape et chaque piège

### Requirement: Barrière de qualité

L'évaluation SHALL rendre un verdict qui autorise ou bloque la bascule de l'index (RG-E4).

#### Scenario: Piège raté
- **WHEN** un seul cas de piège de version échoue alors que les moyennes passent
- **THEN** le verdict est « échouée » et l'index ne bascule pas

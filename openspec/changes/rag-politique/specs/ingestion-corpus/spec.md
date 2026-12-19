## Purpose

Transformer les documents de la politique, publics et internes, en un index versionné et
cherchable, sans qu'aucune métadonnée soit saisie à la main hors exceptions.

| RG | Règle | Scénarios |
|---|---|---|
| RG-I1 | Source unique : le bucket du corpus ; `public/` donne la visibilité `publique`, `interne/` la visibilité `interne`. | Deux sources |
| RG-I2 | Priorité déduite de l'emplacement : CGV 1, procédure et grille 2, FAQ 3. | Deux sources, Grille tarifaire |
| RG-I3 | Chaque document déclare sa période d'effet (« En vigueur du … au … ») ; la grille la déclare par ligne, en colonnes `valide_du` et `valide_au`. Sinon il est rejeté. | Document sans date, Grille tarifaire |
| RG-I4 | Un fichier d'exceptions peut seulement préciser qu'un document en remplace un autre ou qu'il est périmé. | Document périmé |
| RG-I5 | Découpage par structure : 1 règle CGV, 1 question-réponse de FAQ, 1 section de procédure (recoupée au-delà de 400 tokens avec 50 de chevauchement), 1 ligne de tableau avec ses en-têtes. | Découpage par format |
| RG-I6 | Chaque morceau a un identifiant stable (identifiant de règle, sinon document + section), est préfixé de son contexte, porte l'empreinte (hash) de son texte et hérite des métadonnées de son document, sauf la période d'une ligne de grille. | Identifiant stable |
| RG-I8 | Menu, en-tête et pied de page des pages HTML, en-têtes et pieds répétés des PDF, table des matières et historique des modifications des exports de wiki (Markdown) n'apparaissent dans aucun morceau ; un tableau coupé sur deux pages est reconstitué. | PDF mis en page, Page HTML exportée, Export de wiki |
| RG-I9 | L'ingestion se déclenche par un endpoint authentifié ; chaque passage est journalisé, mesuré par étape (documents lus et rejetés avec raison, morceaux, tokens, durée, coût estimé, verdict) et conservé dans un historique. | Passage tracé |
| RG-I7 | Un index porte le modèle d'embedding qui l'a construit ; il ne devient actif que si l'évaluation réussit, et l'ancien reste restaurable. | Bascule refusée, Retour arrière |
| RG-I10 | Un document a pour identité son chemin dans le bucket. Rejeté, il garde ses morceaux de l'index actif ; jamais indexé, il est absent ; supprimé du bucket, il disparaît. | Document sans date, Rejet jamais indexé, Document supprimé |
| RG-I11 | L'index ne bascule pas si un document repris et celui qui le remplace sont en vigueur à la même date, ni si un document jamais indexé est rejeté alors qu'un chemin a disparu. | Versions qui se chevauchent, Renommage suspect |

## ADDED Requirements

### Requirement: Lecture des sources

L'ingestion SHALL lire le bucket du corpus et en déduire visibilité, priorité, période d'effet et
statut de chaque document (RG-I1, RG-I2, RG-I3, RG-I4).

#### Scenario: Deux sources
- **WHEN** l'ingestion lit une page CGV de `public/` et une procédure de `interne/`
- **THEN** la page est `publique` de priorité 1 et la procédure `interne` de priorité 2

#### Scenario: Grille tarifaire
- **WHEN** deux lignes de la grille ont des périodes différentes
- **THEN** chaque morceau porte la période de sa ligne et la priorité 2

#### Scenario: Document périmé
- **WHEN** le fichier d'exceptions déclare la FAQ v1 périmée
- **THEN** aucun morceau de la FAQ v1 n'est cherchable

### Requirement: Document rejeté

L'ingestion MUST rejeter un document incomplet sans bloquer les autres, et SHALL conserver sa
dernière version indexée (RG-I3, RG-I10).

#### Scenario: Document sans date
- **WHEN** un document déjà indexé ne déclare plus de période d'effet
- **THEN** il est rejeté, ses anciens morceaux restent cherchables et les autres documents sont mis à jour

#### Scenario: Rejet jamais indexé
- **WHEN** un nouveau document est rejeté
- **THEN** il est absent du nouvel index et le rejet est signalé

#### Scenario: Document supprimé
- **WHEN** un document indexé n'est plus dans le bucket
- **THEN** aucun de ses morceaux n'est dans le nouvel index

### Requirement: Découpage

L'ingestion SHALL découper chaque document selon sa structure en morceaux à identifiant
stable, préfixés de leur contexte, sans le bruit de mise en page (RG-I5, RG-I6, RG-I8).

#### Scenario: Découpage par format
- **WHEN** l'ingestion découpe une ligne de la grille tarifaire
- **THEN** le morceau contient cette ligne précédée des en-têtes de colonnes

#### Scenario: PDF mis en page
- **WHEN** une procédure PDF a un pied de page « Confidentiel · p. 2/5 » et un tableau sur deux pages
- **THEN** aucun morceau ne contient ce pied de page et le tableau donne une ligne par morceau, en-têtes compris

#### Scenario: Page HTML exportée
- **WHEN** une page FAQ contient le menu et le pied de page du site
- **THEN** aucun morceau ne contient ce menu ni ce pied de page

#### Scenario: Export de wiki
- **WHEN** une procédure Markdown commence par une table des matières et finit par un historique des modifications
- **THEN** aucun morceau ne contient ni l'une ni l'autre

#### Scenario: Identifiant stable
- **WHEN** on relance l'ingestion sur un corpus inchangé
- **THEN** chaque morceau garde le même identifiant, le même texte et la même empreinte

### Requirement: Index versionné

Chaque ingestion SHALL produire une nouvelle version d'index, activée seulement si
l'évaluation réussit et si le corpus est cohérent, l'ancienne restant restaurable (RG-I7, RG-I11).

#### Scenario: Bascule refusée
- **WHEN** l'évaluation du nouvel index échoue
- **THEN** l'index actif reste l'ancien et le rapport dit pourquoi

#### Scenario: Versions qui se chevauchent
- **WHEN** la v1 reprise n'a pas de date de fin et que la v2 qui la remplace est en vigueur
- **THEN** l'index actif reste l'ancien et le rapport nomme les deux documents

#### Scenario: Renommage suspect
- **WHEN** un document jamais indexé est rejeté et qu'un chemin indexé a disparu du bucket
- **THEN** l'index actif reste l'ancien et le rapport nomme les deux chemins

#### Scenario: Retour arrière
- **WHEN** on réactive une version précédente
- **THEN** les recherches suivantes utilisent cette version

### Requirement: Déclenchement et traçabilité

L'ingestion SHALL être déclenchée par un endpoint authentifié, et chaque passage MUST laisser un
historique mesuré et consultable (RG-I9).

#### Scenario: Passage tracé
- **WHEN** un passage rejette un document et produit 180 morceaux
- **THEN** l'historique montre le rejet et sa raison, les morceaux, tokens, durées, coût et verdict par étape

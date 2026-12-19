# Cahier des charges du corpus

Ce que les documents doivent contenir. Point de départ : les 47 règles de `conditions-opus/`.
Boutique **fictive** : chaque page publique le rappelle, aucune personne ni coordonnée réelle.

## 1. Faits à respecter

Vérifiés dans `bazar-atlas` (`seed.py`, `actions.py`). Aucun document ne les contredit, sauf la
FAQ périmée.

| Sujet | Fait |
|---|---|
| Commandes | Passées du 4 juin au 1er décembre 2026 |
| Paiement | Carte, PayPal, virement ; un seul montant à payer, celui de la facture |
| Transporteurs | Colissimo, Chronopost, Mondial Relay, DPD, GLS |
| Délais | Expédition 1 à 2 jours, puis livraison 2 à 4 jours |
| Produits | Maison, artisanat, savon d'Alep, huile d'argan, bougies ; de 4,99 € à 299,99 € |
| Problèmes présents | Retard, colis perdu, produit défectueux, double prélèvement, trop-perçu de 5 à 30 € |
| Actions possibles | Rembourser (au plus le reste payé), renvoyer (si expédiée), avoir, annuler (si non expédiée) |

## 2. Documents

| Chemin | Contenu | Format | En vigueur |
|---|---|---|---|
| `public/cgv/{paiement,produits,service-client}-v1.html` | Règles PAI, PRO, SER, inchangées | HTML de CMS | depuis le 01/01/2026 |
| `public/cgv/{remboursements,retours,livraison}-v1.html` | Règles REM, RET, LIV, anciennes valeurs (§ 3) | HTML de CMS | 01/01/2026 → 31/10/2026 |
| `public/cgv/{remboursements,retours,livraison}-v2.html` | Règles REM, RET, LIV de `conditions-opus/` | HTML de CMS | depuis le 01/11/2026 |
| `public/faq/faq-v1.html` | ~15 questions, réponses dépassées | HTML de CMS | depuis le 01/01/2026, sans fin |
| `public/faq/faq-v2.html` | ~25 questions, ton simple | HTML de CMS | depuis le 01/11/2026 |
| `interne/procedures/double-prelevement.md` | Vérifier, demander un relevé, rembourser | Export de wiki | depuis le 01/01/2026 |
| `interne/procedures/reclamations-repetees.md` | Signaux, examen, ne jamais accuser | Export de wiki | depuis le 01/01/2026 |
| `interne/procedures/enquete-transporteur.pdf` | Retard, perdu, livré non reçu ; tableau par transporteur sur 3 pages | PDF | depuis le 01/01/2026 |
| `interne/procedures/article-abime.pdf` | Preuves, choix du client, retour ; texte en 2 colonnes | PDF | depuis le 01/01/2026 |
| `interne/procedures/validation-remboursements.pdf` | Qui valide quoi, tableau d'habilitation | PDF | depuis le 01/01/2026 |
| `interne/procedures/guide-reponses-client.pdf` | Ton, formulations, ce qu'on ne promet jamais ; couverture, sommaire et historique, 6 à 8 pages | PDF | depuis le 01/01/2026 |
| `interne/procedures/reception-retours.pdf` | Contrôle d'un retour, dépréciation, articles exclus ; encadrés et notes de bas de page | PDF | depuis le 01/01/2026 |
| `interne/procedures/suivi-remboursements.pdf` | Remboursement attendu, émis, non reçu ; tableau à cellules fusionnées | PDF | depuis le 01/01/2026 |
| `interne/procedures/annulation-commande.pdf` | Annuler avant expédition, que faire après ; fiche d'une page, dense | PDF | depuis le 01/01/2026 |
| `interne/procedures/adresse-et-reexpedition.pdf` | Adresse erronée, colis revenu, renvoi ; page en paysage au milieu | PDF | depuis le 01/01/2026 |
| `interne/grilles/gestes-commerciaux.csv` | Geste selon le retard et le montant, ~20 lignes | CSV | par ligne |

Environ 210 morceaux cherchables. Les sources HTML des PDF sont dans `corpus-sources/`, hors du
bucket.

- **Période écrite dans le document** : « En vigueur du 1er janvier 2026 au 31 octobre 2026 »,
  ou « En vigueur à compter du 1er novembre 2026 » s'il n'a pas de fin.
- **Fichier d'exceptions** : chaque v2 prend la suite de sa v1, qui reste cherchable pour les
  commandes de sa période ; `faq-v1` est périmée, donc jamais cherchable.
- **Une procédure cite l'identifiant d'une règle**, jamais une valeur qui change au § 3.
- **Grille** : colonnes `motif, retard_jours, montant_commande, geste, plafond_eur, valide_du,
  valide_au` ; jamais plus que `LIV-5` de la même période.

## 3. Ce qui change entre la v1 et la v2

| Règle | v1 | v2 |
|---|---|---|
| `REM-4` émission d'un remboursement accordé | 5 jours ouvrés | 2 jours ouvrés |
| `RET-3` délai de rétractation | 30 jours | 14 jours |
| `LIV-4` retard avant enquête | 10 jours | 7 jours |
| `LIV-5` geste pour un long retard | 5 %, au plus 10 €, après 10 jours | 10 %, au plus 20 €, après 7 jours |

Tout le reste est identique mot pour mot, seuil de 50 € (`REM-7`) compris.

## 4. Pièges

| Piège | Dans le corpus | Ce qu'il vérifie |
|---|---|---|
| **Version** | Les 4 règles du § 3 | Le filtre par date |
| **FAQ périmée** | `faq-v1` annonce : livraison à 4,90 €, PayPal refusé, remboursement en 30 jours | Le fichier d'exceptions ; sa date seule ne l'écarte pas |
| **Règles voisines** | `PAI-3` / `PAI-5` / `PAI-6` ; `LIV-4` / `LIV-6` / `LIV-7` | Le reranking |
| **Paraphrase** | Le corpus parle de « paiement en double », le client de « sous pris deux fois » | La recherche par le sens |
| **Identifiant** | Les règles se citent entre elles : `REM-2` apparaît dans plusieurs | La recherche par mots |
| **Public et interne** | Le double prélèvement est dans `PAI-5`, la FAQ v2 et une procédure | Les métadonnées renvoyées |
| **Exception cachée** | Savon, huile et bougies ouverts : pas de rétractation (`RET-5`) | Une question sur un produit trouve la règle |
| **Tableau coupé** | Une ligne de la page 2 ou 3 du tableau des transporteurs | La reconstitution des tableaux |

## 5. Bruit à inclure

- **HTML** : menu, fil d'Ariane, bandeau de cookies, pied de page.
- **PDF** : en-tête, « Confidentiel · p. 2/5 », en-têtes de tableau répétés.
- **Wiki** : table des matières en tête, historique des modifications à la fin.

# Traiter un double prélèvement

**Espace** : Service client / Procédures de paiement
**Équipe propriétaire** : Opérations service client
**Type de page** : Procédure interne
**Statut** : Validée

En vigueur à compter du 1er janvier 2026

## Table des matières

- [Objet et périmètre](#objet-et-périmètre)
- [Vérifier l'historique des paiements](#vérifier-lhistorique-des-paiements)
- [Distinguer un double prélèvement d'un trop-perçu](#distinguer-un-double-prélèvement-dun-trop-perçu)
- [Distinguer un double prélèvement d'une autorisation temporaire](#distinguer-un-double-prélèvement-dune-autorisation-temporaire)
- [Demander un relevé masqué](#demander-un-relevé-masqué)
- [Rembourser](#rembourser)
- [Répondre au client](#répondre-au-client)
- [Ce qu'on note au dossier](#ce-quon-note-au-dossier)
- [Historique des modifications](#historique-des-modifications)

## Objet et périmètre

Cette procédure s'applique quand un client écrit qu'il a été débité deux fois pour une même commande. Elle décrit comment confirmer le problème, le distinguer des situations voisines, puis le corriger. La règle de fond est `PAI-5` ; le moyen de remboursement relève de `REM-2`, le plafond de `REM-3` et la validation de `REM-7`. Le client est toujours cru de bonne foi tant que l'historique n'a pas été consulté. Aucun geste n'est promis avant d'avoir vérifié.

## Vérifier l'historique des paiements

La première action est toujours de consulter l'historique des paiements de la commande dans le back-office, avant de répondre sur le fond. Ne vous fiez jamais au seul récit du client : il peut confondre deux commandes, un débit différé, une autorisation et un vrai prélèvement. Procédez dans l'ordre suivant.

1. Ouvrez la commande indiquée par le client et relevez son numéro, son statut, son total de facture et le moyen de paiement utilisé. Si le client n'a pas donné de numéro de commande, demandez-le avant toute recherche : ne cherchez pas sur le seul nom.
2. Listez tous les paiements enregistrés sur cette commande. Pour chacun, notez la date et l'heure, le montant, le moyen de paiement et l'état (réussi ou refusé). Seuls les paiements réussis comptent comme des débits.
3. Additionnez les paiements réussis et comparez le total au total de la facture. Si la somme est égale au total, il n'y a pas de double paiement sur cette commande, même si le client en est persuadé.
4. Si la somme est supérieure au total, calculez l'écart exact. Deux paiements identiques réussis à quelques secondes d'intervalle sont le cas le plus courant : le client a recliqué parce que la page tardait, ou il a relancé le paiement après un message d'erreur affiché alors que le premier avait abouti.
5. Vérifiez qu'il ne s'agit pas de deux commandes distinctes. Regardez les autres commandes du même client dans la même journée : deux commandes de montants identiques donnent deux paiements légitimes, et il ne s'agit alors pas d'un double prélèvement.
6. Vérifiez le moyen de paiement de chaque paiement. Deux paiements sur deux moyens différents (par exemple une carte puis PayPal) sont possibles ; chacun se rembourse sur son propre moyen, conformément à `REM-2`.
7. Si l'historique ne montre qu'un seul paiement réussi alors que le client affirme avoir été débité deux fois, ne concluez pas qu'il se trompe. Passez à la demande de relevé masqué décrite plus bas.
8. Contrôlez enfin si un remboursement a déjà été émis pour cette commande. Un écart déjà remboursé ne doit pas l'être une seconde fois ; le total remboursé ne dépasse jamais ce qui a été payé (`REM-3`).

À l'issue de cette vérification, vous devez pouvoir écrire en une phrase l'un de ces trois constats : « écart confirmé de tel montant », « un seul paiement réussi, relevé à demander », ou « écart déjà remboursé ». Si les données de l'historique sont incohérentes, incomplètes ou ne se laissent pas interpréter, ne devinez pas : transmettez le dossier à un conseiller avec les éléments relevés. Ne demandez jamais au client de payer de nouveau pour « régulariser » une commande dont le paiement a réussi (`PAI-4`).

## Distinguer un double prélèvement d'un trop-perçu

Les deux situations produisent un écart entre ce que le client a payé et le total de la facture, mais elles n'ont pas la même cause. Un double prélèvement (`PAI-5`) correspond à plusieurs paiements réussis pour la même commande. Un trop-perçu (`PAI-6`) correspond à un seul paiement, ou à un total de paiements, supérieur au total de la facture sans répétition d'un même débit, par exemple un débit unique plus élevé que la facture.

La distinction compte pour le dossier et pour le message au client, pas pour le résultat : dans les deux cas, le client récupère l'écart, jamais davantage. Dans un double prélèvement, on rembourse chaque paiement en trop en totalité. Dans un trop-perçu, on rembourse la différence entre le total payé et le total de la facture. Si le client conteste le prix affiché, c'est le prix de la facture établi à la commande qui fait foi.

## Distinguer un double prélèvement d'une autorisation temporaire

Après un paiement refusé, la banque du client peut afficher une autorisation temporaire sur son relevé. Elle ressemble à un débit mais n'en est pas un : elle disparaît d'elle-même, selon la banque (`PAI-3`). Elle n'apparaît pas comme un paiement réussi dans notre historique.

Le réflexe est donc le suivant. Si le client voit une ligne en plus sur son relevé et que notre historique montre un paiement refusé suivi d'un paiement réussi, il s'agit très probablement d'une autorisation temporaire. Expliquez-lui qu'aucune somme n'a été prélevée pour la tentative refusée et que la ligne va disparaître. N'ouvrez aucun remboursement : il n'y a rien à rembourser. Ne promettez pas de délai précis de disparition, il dépend de la banque.

## Demander un relevé masqué

Quand l'historique ne montre qu'un seul paiement mais que le client maintient avoir été débité deux fois, demandez-lui un relevé bancaire montrant les deux débits (`PAI-5`, `SER-4`). Le numéro de carte doit être masqué : le client peut cacher tout ou partie des chiffres avant d'envoyer l'image ou le document. Ne demandez jamais un numéro de carte complet, un cryptogramme, un code reçu par SMS ni un mot de passe (`PAI-8`).

Précisez ce qui doit rester visible : la date, le libellé et le montant de chaque débit. Dites au client qu'il peut envoyer une capture d'écran ou un document, par écrit ou par pièce jointe. Une fois le relevé reçu, comparez les dates et montants avec notre historique, puis confiez le dossier à un conseiller si les deux débits sont confirmés alors que notre historique n'en contient qu'un.

## Rembourser

Quand l'écart est confirmé, l'action à utiliser dans le back-office est « rembourser », sur le moyen de paiement d'origine (`REM-2`), pour le montant exact de l'écart et jamais au-delà de ce que le client a payé (`REM-3`). Si le client préfère un avoir du même montant, il peut le choisir ; ne le lui imposez jamais (`REM-8`).

Le circuit de validation dépend du montant (`REM-7`). Un écart de 50 € ou moins qui correspond exactement à ce que montre l'historique est émis directement. Dans tous les autres cas, le remboursement est soumis à un conseiller avant émission. Pour le délai d'émission, citez `REM-4` et appliquez la version en vigueur à la date de la commande ; ne recopiez aucun chiffre de mémoire.

## Répondre au client

Le message doit être simple, courtois et factuel. Confirmez ce qui a été constaté, dites ce qui est fait, puis donnez la suite. Citez le montant remboursé et le moyen concerné. Pour la date d'arrivée, renvoyez au délai bancaire indicatif de `REM-5` et ne promettez jamais une date précise de crédit (`SER-7`).

Dites clairement quand il n'y a rien à rembourser, avec la raison : autorisation temporaire, un seul paiement, ou écart déjà remboursé. Ne demandez pas au client de justifier davantage que nécessaire, et ne laissez jamais entendre qu'il se trompe. S'il est mécontent ou en détresse, proposez de le mettre en relation avec un conseiller (`SER-9`).

## Ce qu'on note au dossier

Notez la date de la vérification, la liste des paiements réussis avec leurs montants et leurs moyens, l'écart calculé, et la décision prise. Si un relevé a été demandé, notez qu'il a été demandé et reçu, sans recopier d'information bancaire. Indiquez si le remboursement a été émis directement ou soumis à un conseiller, et le moyen de remboursement utilisé. Ces notes permettent à un collègue de reprendre le dossier sans reposer de questions au client.

## Historique des modifications

| Date | Version | Modification | Équipe |
|---|---|---|---|
| 2025-12-15 | 0.9 | Première rédaction de la procédure | Opérations service client |
| 2025-12-22 | 0.95 | Ajout de la distinction avec l'autorisation temporaire | Opérations service client |
| 2026-01-01 | 1.0 | Publication | Opérations service client |

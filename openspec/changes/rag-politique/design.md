# Conception technique

## Contexte

- Corpus de départ : `annexes/conditions-opus/` (47 règles, écrites par Opus) — sert de faits, réécrit par Sonnet.
- Petit corpus (~200 morceaux), mais base vectorielle réelle : la similarité n'est pas recodée.
- Budget < 10 € : aucun service à coût fixe (pas de Vector Search, RAG Engine, Cloud SQL) ; Qdrant en offre gratuite.
- Outillage identique à `bazar-agent` : uv, ruff, pytest, Terraform, `europe-west1`.
- Exploration complète : `../architecture/exploration-jalon4-paiement-rag.md`.

## Architecture

```mermaid
flowchart LR
    subgraph Ingestion [POST /ingestions : nuit, push, à la main]
        B[(Bucket corpus : public/ HTML, interne/ MD PDF CSV)] --> L[Docling]
        L --> M[Métadonnées + exceptions] --> D[Découpage] --> E[Embeddings] --> I[(Qdrant collection N)]
        I --> V{Évaluation} -->|réussie| C[alias courant → N]
    end
    A[Agent] -->|MCP| R[Serveur MCP Cloud Run]
    C --> R
    R --> H[Qdrant : pré-filtre, dense + creux, RRF] --> K[Reranking Gemini Flash] --> A
```

Une collection Qdrant par version d'index (`politique_N`) ; l'alias `politique_courant` désigne
l'active (bascule et retour arrière). Métadonnées de collection : modèle d'embedding.
Rapports d'évaluation sur GCS.

### Format d'un morceau (point Qdrant)

```json
{
  "id": "uuid5(identifiant)",
  "vector": {
    "dense": [0.012, -0.031, "…768 valeurs"],
    "creux": {"indices": [1842, 90311, 4410], "values": [1, 1, 2]}
  },
  "payload": {
    "identifiant": "REM-4@cgv-remboursements-v2",
    "texte": "Remboursements › REM-4 · Délai d'émission\nUne fois le remboursement accordé…",
    "contexte": "Remboursements › REM-4 · Délai d'émission",
    "document": "cgv-remboursements-v2",
    "chemin": "public/cgv/remboursements-v2.html",
    "format": "html",
    "section": ["Remboursements", "REM-4 · Délai d'émission"],
    "page": null,
    "visibilite": "publique",
    "priorite": 1,
    "valide_du": "2026-11-01",
    "valide_au": null,
    "statut": "actif",
    "remplace": "cgv-remboursements-v1",
    "tokens": 74,
    "empreinte": "sha256:9f2c…",
    "ingestion": "2026-12-18T02:00:00Z#a1b2c3"
  }
}
```

- `texte` = `contexte` + contenu : c'est lui qui est vectorisé (dense et creux) et renvoyé à l'agent.
- `identifiant` = règle (`REM-4`) ou section (`proc-double-prelevement#verifier`), suivi du document ; `id` en est dérivé (UUID v5), donc stable.
- Dates au format ISO ; `valide_au` vide = sans fin. Le filtre par date porte sur `valide_du` et `valide_au`.
- `creux` : indices = termes de notre tokenisation hachés, values = fréquences ; Qdrant applique l'IDF.

### Fonctionnement pas à pas

**Ingestion (à chaque passage)**

1. Docling lit chaque fichier du bucket en document structuré ; le bruit est retiré (menu et
   pied de page HTML, en-têtes et pieds PDF, table des matières et historique des wikis).
2. Découpage par structure : 1 règle, 1 question-réponse, 1 section, 1 ligne de tableau.
   Le **contexte** est construit par le code, sans LLM : chemin des titres
   (`document › section › règle`), mis en préfixe du texte.
3. Chaque morceau devient un point Qdrant :
   - **payload** : texte et métadonnées → sert au **filtre** ;
   - **vecteur dense** : 768 nombres calculés par Gemini → le **sens** ;
   - **vecteur creux** : ses mots → les **mots exacts** (détail ci-dessous).
4. Document rejeté : ses points sont recopiés depuis `politique_courant`, filtrés sur `chemin`
   (index de payload) ; si le modèle d'embedding a changé, les vecteurs sont recalculés depuis `texte`.
5. Qdrant construit seul ses index : index inversé (creux), index vectoriel (dense).

**Vecteur creux**

- Tokenisation : minuscules, accents retirés, mots vides retirés, racinisation Snowball
  (`remboursement`, `remboursé` → `rembours`), identifiants et montants gardés entiers.
- Comptage : un terme distinct = une entrée, avec son nombre d'apparitions. Sac de mots :
  l'ordre est perdu.
- Chaque terme est **haché** en position (`hash(terme) % 2³²`) ; la même fonction sert à
  l'ingestion et à la recherche, donc pas de dictionnaire à stocker.
- Seules les positions non nulles sont stockées : `indices` = hachages, `values` = fréquences.
  Ex. `{"indices": [1842, 90311, 4410], "values": [2, 1, 1]}` (rembours ×2, accord, jour).
- Qdrant en tire un index inversé : `1842 → REM-1, REM-4, PAI-5…`, et applique l'IDF
  (mot rare = poids fort) : c'est BM25 sous forme de vecteur.
- Le dense, lui, a 768 « dimensions de sens » abstraites, toutes remplies, sans mot associé.
- À ne pas confondre : `tokens` du payload = tokens Gemini, pour mesurer la taille.

**Recherche (à chaque question)**

1. **Filtre** sur le payload seulement : morceaux valides à `date_commande` et non périmés.
2. La question est transformée de la même façon : dense (Gemini, `RETRIEVAL_QUERY`) et creux
   (même tokenisation, même hachage).
3. Deux classements des morceaux restants : par le sens (dense) et par les mots communs
   pondérés par leur rareté (creux).
4. Fusion RRF des deux classements → 10 premiers.
5. Reranking : Gemini Flash relit la question avec chaque morceau, note de 0 à 10 → 5 premiers.
6. Renvoi à l'agent des **morceaux** (texte + payload), pas des documents entiers.

Un mot commun ne suffit pas : il faut être mieux classé que les autres. Le dense trouve les
paraphrases, le creux les mots exacts, le filtre garantit la bonne version. Le RAG cherche et
classe ; l'agent raisonne.

## Décisions

- **Docling lit tous les formats** en un document structuré ; notre stratégie découpe dessus. Écarté : lecteurs bas niveau (le but est la stratégie, pas le PDF), Document AI (comparaison plus tard).
- **Service Cloud Run `POST /ingestions`** (comme l'agent), Python simple, étapes `lire → découper → vectoriser → reprendre les rejets → contrôler → évaluer → basculer`, reconstruction complète ; appelé par Scheduler, Cloud Build et à la main. Écarté : Cloud Run Job (pas d'endpoint), Dataflow (millions de documents), Composer (coût fixe), Dagster (inutile à 5 étapes).
- **Corpus dans un bucket, lu à la source** ; HTML = pages exportées de CMS avec leur gabarit. Écarté : site simulé parcouru par robot (n'ajoute qu'un réaffichage).
- **Identité d'un document = `chemin`** : connu même si le contenu est illisible ; un fichier n'est jamais renommé, une nouvelle version est un nouveau fichier. Écarté : hash, qui change à chaque modification.
- **Traçabilité** : journaux JSON structurés par étape (Cloud Logging), registre `ingestions/{id}` dans Firestore (mesures, rejets, verdict), rapport détaillé sur GCS.
- **Un seul projet, trois packages** : `pipeline` (batch), `serveur` (MCP), `commun` (vectorisation et recherche) ; `pipeline` et `serveur` ne s'importent pas. Deux images : pipeline avec Docling, serveur sans. Écarté : workspace de trois projets, dépôts séparés (trop lourds ici).
- **`gemini-embedding-001`, 768 dimensions**, `RETRIEVAL_DOCUMENT` / `RETRIEVAL_QUERY`. Écarté : modèle local, image lourde.
- **Qdrant Cloud** : filtres par intervalle avant recherche, hybride dense + creux et fusion RRF natifs. Écarté : recherche en mémoire (similarité recodée), Firestore (filtre par égalité seulement, pas d'hybride), Cloud SQL pgvector (coût fixe).
- **Vecteurs creux de notre tokenisation** (minuscules, accents, mots vides, Snowball, identifiants et montants entiers), IDF calculé par Qdrant ; **reranking Gemini Flash** en sortie structurée. Écarté : API de classement Vertex (comparaison).
- **Recherche dans `commun/`**, FastMCP en façade ; l'évaluation l'appelle directement, sans MCP, sur l'index pas encore actif. **Corpus par un sous-agent Sonnet**, PDF générés depuis HTML mis en page (WeasyPrint : en-têtes, pieds, tableau sur 2 pages, colonnes) ; golden set par Opus, écrit sans voir le corpus.

## Risques

- [PDF mal lu par Docling : titres ou tableau perdus] → tests RG-I8 sur chaque PDF ; comparaison possible avec Document AI.
- [Offre gratuite Qdrant suspendue après inactivité] → l'ingestion nocturne la garde active ; reconstruction complète possible à tout moment.
- [Golden set trop proche du corpus] → questions écrites avant lecture du corpus, formulations reprises du golden set de l'agent.

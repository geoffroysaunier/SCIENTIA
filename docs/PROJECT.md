# Projet SCIENTIA

> Encyclopédie scientifique locale, open source, portable et auditable.
>
> **Principe directeur** : L'IA propose, l'humain valide. Aucune écriture automatique dans la base validée.

**Date de mise à jour :** 2026-12-17
**Statut global :** Socle et bibliothèque fonctionnels — consolidation en cours
**Environnement :** WSL Ubuntu 26.04 · Python 3.14 · `.venv` · pytest · Git (CI : Linux, Windows, macOS)
**Chemin :** `~/PROJECTS/SCIENTIA`
**Tests actuels :** 436 passed

**Légende :**
- `[ ]` à faire
- `[~]` partiellement implémenté
- `[x]` implémenté et couvert par des tests
- `[!]` bloqué

---

## Règle anti-duplication

Avant toute nouvelle micro-tâche :

1. Identifier le module concerné.
2. Lire les fonctions publiques déjà présentes.
3. Lire les tests existants.
4. Ne créer une fonction, une table ou un test que s’ils n’existent pas.
5. Compléter ou corriger l’existant plutôt que recréer un module parallèle.

`docs/PROJECT.md` est la source de vérité pour la feuille de route.
Le code et les tests sont la source de vérité pour les fonctionnalités réellement disponibles.

---

## Principes non négociables

- [x] 100 % open source
- [x] Fonctionnement local, sans cloud obligatoire
- [x] Aucune donnée ne quitte la machine sans action explicite
- [x] Toute réponse factuelle est liée à une source identifiable
- [x] Sans source suffisante : « information non vérifiable »
- [x] L’agent n’écrit jamais directement dans la base validée
- [x] Toute fiche ou correction générée par l’IA est d’abord un brouillon
- [x] Calculs faits ou vérifiés par un moteur dédié
- [x] Domaines scientifiques ouverts et extensibles
- [x] Modules indépendants, testables et remplaçables

---

## Environnement

- [x] WSL Ubuntu 26.04
- [x] Python 3.14 + `.venv`
- [x] `pyproject.toml`
- [x] pytest opérationnel
- [x] Git initialisé + identité configurée
- [x] `.gitignore`
- [x] ruff
- [x] mypy
- [x] CI GitHub Actions (Linux, Windows, macOS)

```bash
cd ~/PROJECTS/SCIENTIA
source .venv/bin/activate
pytest -q
```

---

## Intégration continue (CI)

La CI s'exécute avec GitHub Actions (`.github/workflows/ci.yml`). Chaque job lance Ruff, Mypy et Pytest.

### Sans tag (usage courant)

Un `git push` sur `master` ou une pull request lance seulement les tests Linux : Ubuntu avec Python 3.11 et 3.14. Cela garde un CI rapide et limite la consommation de minutes.

### Avec tag (validation complète)

Un tag de version `v*` lance la matrice complète : Ubuntu (3.11 et 3.14), Windows (3.14) et macOS (3.14). À faire à la fin d'un lot de travail ou avant une release, quand `master` est propre et poussé :

    git tag v0.1.0
    git push origin v0.1.0

Le numéro de version est un exemple. Windows et macOS sont plus lents et consomment plus de minutes que Linux, ce qui explique cette limitation aux tags.

---

## Cartographie des modules

| Module | Fichiers | Fonctionnalités testées | Statut |
|---|---|---|---|
| `audit` | `log.py` | Journal d’événements d’audit | `[x]` |
| `backup` | `backup.py` | Création et liste des sauvegardes de la base | `[x]` |
| `chat` | `answers.py`, `conversations.py` | Conversations, messages, réponses RAG enregistrées, liste et suppression | `[~]` |
| `citations` | `citations.py` | Citations persistées avec identifiant, pages et export BibTeX | `[x]` |
| `cli` | `main.py` | Interface CLI avec version, répertoire de données, documents, citations, domaines, conversations, sauvegardes et questions RAG | `[x]` |
| `compute` | `units.py` | Unités et conversions | `[~]` |
| `core` | `config.py`, `database.py`, `events.py`, `logging.py`, `offline.py`, `permissions.py` | Configuration, SQLite, permissions, journalisation, événements, mode hors ligne | `[x]` |
| `export` | `markdown.py` | Export Markdown des notes | `[x]` |
| `ide` | `validation.py` | Validation syntaxique Python | `[x]` |
| `ingest` | `chunking.py`, `embeddings.py`, `extract.py`, `indexing.py`, `pipeline.py`, `queue.py` | Salle d’attente, extraction PDF, découpage, embeddings, indexation, pipeline | `[x]` |
| `library` | `documents.py`, `drop_import.py`, `import_errors.py`, `preview.py` | Documents, import, versions, archivage, historique, recherche, filtres, métadonnées, aperçu, erreurs | `[x]` |
| `llm` | `local.py` | Enregistrement, persistance, liste et disponibilité des modèles locaux | `[~]` |
| `projects` | `notes.py` | Projets et notes | `[x]` |
| `search` | `semantic.py` | Recherche sémantique dans les fragments indexés | `[x]` |
| `security` | `paths.py` | Validation de chemins et prévention de traversée | `[x]` |
| `taxonomy` | `classification.py`, `domains.py`, `tags.py`, `tree.py` | Domaines, tags, classification, historique, arborescence | `[x]` |
| `validation` | `claims.py` | Affirmations et fiabilité scientifique | `[~]` |
| `web` | `controlled_search.py`, `fetch.py` | Construction d'une URL de recherche limitée aux domaines autorisés ; récupération de pages (`fetch_page`) : permission `web:fetch`, https uniquement, domaine revérifié à chaque redirection, mode hors ligne, limites de taille et de délai, texte uniquement, échecs HTTP, réseau et délai regroupés dans `FetchFailedError` ; commande `scientia web fetch` | `[~]` |
| `plugins` | — | Extensions | `[ ]` |

---

## Architecture réelle

```text
SCIENTIA/
├── .github/workflows/
│   └── ci.yml
├── docs/
│   └── PROJECT.md
├── plugins/
├── scripts/
├── src/scientia/
│   ├── audit/
│   ├── backup/
│   ├── chat/
│   ├── citations/
│   ├── cli/
│   ├── compute/
│   ├── core/
│   ├── export/
│   ├── ide/
│   ├── ingest/
│   ├── library/
│   ├── llm/
│   ├── projects/
│   ├── search/
│   ├── security/
│   ├── taxonomy/
│   ├── validation/
│   └── web/
├── tests/unit/
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── README.md
└── .gitignore
```

---

## Brique 1 — Socle technique

- [x] Configuration locale
- [x] Journalisation
- [x] Bus d’événements
- [x] Base SQLite
- [x] Permissions
- [x] Mode hors ligne strict
- [x] Conversations et messages
- [x] Brique 1 validée fonctionnellement
- [x] Migrations versionnées : `PRAGMA user_version`, 14 migrations dans `core/database.py`
- [ ] Statuts de validation
- [ ] Export complet de la base

| Jalon | Critère | Statut |
|---|---|---|
| J1 — Socle | Config, logs, événements, SQLite, permissions, hors ligne | `[x]` Validé — migrations et stockage avancé à prévoir |

---

## Brique 2 — Bibliothèque documentaire

### 2.1 Gestion des documents

- [x] Importer un fichier PDF
- [x] Importer plusieurs fichiers
- [x] Importer un dossier entier
- [x] Détecter le type de fichier
- [x] Calculer le hash du document
- [x] Détecter les doublons
- [x] Gérer les versions
- [x] Supprimer ou archiver un document
- [x] Conserver l’historique
- [x] Import par glisser-déposer

### 2.2 Arborescence et classification

- [x] Créer des domaines racine
- [x] Créer des sous-domaines
- [x] Créer des étiquettes libres
- [x] Assigner un document à plusieurs domaines
- [x] Renommer, fusionner ou supprimer un domaine
- [x] Proposer une classification automatique
- [x] Permettre la correction humaine
- [x] Conserver l’historique de classification

### 2.3 Interface de bibliothèque

- [x] Afficher l’arborescence
- [x] Rechercher un document
- [x] Filtrer par domaine, type, statut et date
- [x] Ouvrir un aperçu PDF
- [x] Afficher les métadonnées
- [x] Afficher le statut d’indexation
- [~] Permettre le drag-and-drop complet dans l’interface
- [x] Afficher les erreurs d’import

---

## Feuille de route consolidée

### Terminé et testé

- [x] Salle d’attente : ajout, liste, filtre, validation, rejet, retrait
- [x] Extraction PDF
- [x] Découpage en fragments
- [x] Embeddings
- [x] Indexation des fragments
- [x] Pipeline de traitement d’un élément de la salle d’attente
- [x] Citations et export BibTeX
- [x] Projets et notes
- [x] Export Markdown
- [x] Auditabilité
- [x] Interface CLI : version, répertoire de données, documents, conversations, sauvegardes et questions RAG
- [x] Sécurité des chemins
- [x] Recherche web contrôlée
- [x] Validation syntaxique Python
- [x] Recherche sémantique dans un module dédié
- [x] Sauvegarde : création, liste et restauration
- [x] Liste des conversations
- [x] Suppression d’une conversation et de ses messages
- [x] Liste et recherche de documents depuis la CLI
- [x] Affichage des métadonnées d’un document depuis la CLI
- [x] Affichage de l’historique d’un document depuis la CLI
- [x] Création d’une citation depuis la CLI
- [x] Export BibTeX d’une citation depuis la CLI
- [x] Clarification : les citations sont transitoires et ne sont pas persistées
- [x] Affichage des messages d’une conversation depuis la CLI
- [x] Ajout d’un message dans une conversation depuis la CLI
- [x] Liste des domaines depuis la CLI
- [x] Création d’un domaine depuis la CLI
- [x] Affichage de l’arborescence des domaines depuis la CLI
- [x] Renommage d’un domaine depuis la CLI
- [x] Suppression d’un domaine vide depuis la CLI
- [x] Assignation d’un document à plusieurs domaines depuis la CLI
- [x] Fusion de domaines depuis la CLI
- [x] Suppression de toutes les assignations de domaines d’un document depuis la CLI
- [x] Affichage des domaines assignés à un document depuis la CLI
- [x] Persistance des citations avec identifiant stable
- [x] Liste des citations persistées
- [x] Suppression d’une citation persistée
- [x] Liste des citations persistées depuis la CLI
- [x] Suppression d’une citation depuis la CLI
- [x] Récupération d’une citation persistée par identifiant
- [x] Export BibTeX d’une citation persistée depuis la CLI
- [x] Affichage détaillé d’une citation depuis la CLI
- [x] Mise à jour de la page d’une citation persistée
- [x] Mise à jour de la page d’une citation depuis la CLI
- [x] Export BibTeX de toutes les citations depuis la CLI
- [x] Filtrage des citations par document depuis la CLI
- [x] Cartographie documentée du module citations
- [x] Filtrage des citations par texte depuis la CLI
- [x] Comptage des citations avec filtres
- [x] Cartographie documentée du module bibliothèque
- [x] Cartographie bibliothèque corrigée à partir de l’inventaire réel
- [x] Archivage d’un document depuis la CLI
- [x] Suppression d'un document depuis la CLI
- [x] Affichage des versions d'un document depuis la CLI
- [x] Ajout d'une version de document depuis la CLI
- [x] Import d'un répertoire depuis la CLI
- [x] Liste des erreurs d'import depuis la CLI
- [x] Migrations versionnées : `PRAGMA user_version`, 14 migrations dans `core/database.py`
- [x] CI GitHub Actions
- [x] ruff
- [x] mypy
- [x] Restauration de sauvegarde : contrôle d'intégrité et copie de sécurité `scientia-pre-restore-*.db` avant écrasement
- [x] Installation depuis un wheel vérifiée le 14 décembre 2026 : 57 modules, commande `scientia` et `python -m scientia` fonctionnelles dans un environnement vierge
- [x] Métadonnées du paquet : mots-clés, classifiers (sans classifier de licence, déprécié par la PEP 639) et URLs du dépôt et du suivi des problèmes
- [x] Répertoire de données par système : Linux `~/.local/share/scientia`, macOS `~/Library/Application Support/scientia`, Windows `%LOCALAPPDATA%\scientia`
- [x] Tests isolés du profil réel : `HOME`, `USERPROFILE` et `LOCALAPPDATA` redirigés dans `tests/conftest.py`
- [x] CI multiplateforme validée le 17 décembre 2026 : Ubuntu (3.11 et 3.14), Windows (3.14) et macOS (3.14), la matrice complète étant limitée aux tags `v*`
- [x] Validation d'une requête de récupération web : permission `web:fetch`, https uniquement, identifiants refusés, domaine autorisé, mode hors ligne
- [x] Récupération contrôlée de pages web (`fetch_page`) : redirections revérifiées, limites de taille et de type de contenu, ouvreur injectable pour des tests hors réseau
- [x] Commande `scientia web fetch URL --allow-domain DOMAINE [--online]` : hors ligne par défaut, réseau seulement avec `--online`, domaines explicites obligatoires, erreurs en message court avec code de sortie 1 ; connexion réelle validée à la main sur who.int le 18 décembre 2026
- [x] Acquisition 1 : client OpenAlex (`web/openalex.py`) : recherche par titre, résumé et mots-clés (`search.title_abstract_keywords`), tri par citations, filtre accès ouvert, clé facultative `OPENALEX_API_KEY` en en-tête Bearer ; `fetch_page` généralisée (types de contenu, en-têtes) ; test réel validé le 18 décembre 2026 sur « coral reef bleaching »
- [x] Acquisition 3a : `scientia web find SUJET [--type article|book] [--limit N] [--include-closed] --online` (lecture seule) : titre, auteurs, citations, statut d'accès, licence, version, DOI, lien PDF ; champ `version` et propriété `pdf_host` ; test réel validé le 18 décembre 2026
- [x] Acquisition 3b : `web find` affiche la page d'atterrissage quand le PDF manque, accepte `--sort citations|relevance` et signale les auteurs tronqués (`et al.`) ; test réel validé le 18 décembre 2026
- [x] Acquisition 2a : migration 13 et module `acquisition/candidates.py` (table `acquisition_candidates`) : normalisation des titres et des DOI, enregistrement sans doublons (identifiant OpenAlex, DOI, titre normalisé et année), liste filtrable par statut ; permission `acquisition:suggest`
- [x] Acquisition 2b : `web find --save` (enregistrement sans doublons et détection des titres déjà en bibliothèque), `scientia acquire list [--status STATUT]` ; test réel validé le 18 décembre 2026
- [x] Acquisition 3 et 4 : `web find --save` remplace `acquire suggest` ; classement automatique à l'enregistrement (`ouvert disponible` si lien PDF HTTPS, sinon `à acquérir` ; un lien présent ne garantit pas le texte intégral) ; `scientia acquire missing` (consultation hors ligne) ; test réel validé le 18 décembre 2026
- [x] Acquisition 5 : `scientia acquire download ID --allow-domain HOTE --online` (migration 14) : HTTPS, hôte approuvé à chaque appel, redirections revérifiées, taille maximale de 100 Mo, signature `%PDF`, lecture du PDF, nombre de pages, SHA-256, refus des doublons de la bibliothèque, enregistrement sous `acquisition_downloads`, alerte pour les PDF de 4 pages ou moins ; test réel validé le 18 décembre 2026 sur arXiv (115 pages)
- [x] Acquisition 6 : `scientia acquire stage ID` importe le PDF téléchargé dans la bibliothèque (titre de la suggestion), l'ajoute à la salle d'attente, journalise l'événement `acquis` (DOI et URL d'origine) et passe la suggestion au statut `en salle d'attente` ; test réel validé le 19 décembre 2026
- [x] Ingestion CLI : `scientia ingest list|validate|process` ; `process` refuse tout élément non `validé` ; test réel du 19 décembre 2026 : document 1 (115 pages) indexé en 359 fragments en 5 s
- [x] Qualité d'ingestion : normalisation du texte extrait (ligatures, césures) et découpage aux limites de mots ; test réel du 19 décembre 2026 : document 1 réindexé en 363 fragments
- [x] Banc d'évaluation de la génération : `eval/generation.json` (13 questions, groupes de termes obligatoires, termes interdits) et `scripts/eval_generation.py` (modèle et reclasseur chargés une fois, refus comptés à part, réponses écrites dans le répertoire temporaire) ; génération déterministe (`temperature=0.0`) ; mesure du 20 décembre 2026 : Qwen 2.5 3B 11/13, environ 22 s par question à chaud ; le contrôle par termes ne valide pas l'exactitude, il faut relire les échecs
- [x] Contexte de génération : `GENERATION_WINDOW = 1` (fragments voisins), car la formule de la chaleur stochastique se trouvait dans le fragment précédent ; coût mesuré : 22 s par question contre 16 s ; le nombre de passages reclassés (2 à 4) n'a aucun effet mesurable ; une consigne de prompt contre les renvois à des numéros d'équation a dégradé la réponse sur Jarzynski et a été abandonnée

### En cours

- [~] Modèles IA locaux : enregistrement, persistance, liste et disponibilité ; intégration chat à consolider
- [~] Chat scientifique : conversations, messages et réponses RAG enregistrées ; intégration modèle local à consolider
- [~] Fiabilité scientifique : affirmations présentes ; validation et refus à consolider
- [~] Qualité de génération : cas restants du banc (théorème de fluctuation-dissipation, théorème de fluctuation quantique) ; Qwen 2.5 1,5B mesuré à 7/13 avant la fenêtre de contexte, non remesuré ; essai du 20 décembre 2026 avec fenêtre 2, 3 passages et 6000 caractères : 9/13 et 31 s par question, donc plus lent et moins bon (le 3B se dilue dans un contexte plus long, `n_ctx` à 4096) ; les cas 4 et 8 s'arrêtent juste avant la suite du texte, fenêtre asymétrique (1 avant, 2 après) testée le 20 décembre 2026 : 10/13 et 29 s par question, cas 4 et 8 inchangés, cas 5 en régression ; la longueur du contexte n'est donc pas la seule cause
- [~] Calculs : unités et conversions présentes ; moteur de calcul à consolider
- [~] Interface graphique : aperçu PDF disponible ; interface complète à construire

### À faire

- [ ] Acquisition 7 : extraction de texte EPUB (l'extracteur actuel ne gère que les PDF)
- [ ] Acquisition 8 : sources de livres complets en accès ouvert, après validation de chacune

- [ ] Plugins
- [~] Qualité, portabilité et diffusion : portabilité Linux, Windows et macOS validée en CI ; diffusion (release, publication du paquet) à faire

### Dette technique

- [x] Ne pas enregistrer d'événement d'historique avant d'avoir vérifié que le document existe (`archive_document`, `delete_document`)
- [x] `add_document_version` ne vérifie pas que le document existe et enregistre l'événement d'historique après le commit
- [x] `import_documents` classe tout `ValueError` comme « ignoré » : distinguer doublon et autre erreur, et utiliser `import_errors.py`
- [x] La dataclass `ImportError` de `import_errors.py` masque l'exception native `ImportError` : la renommer (ex. `ImportErrorRecord`)
- [x] Commande CLI pour lister `import_errors`
- [x] Vérifier que les tests CLI n'utilisent jamais `config=None` (base par défaut) : toujours passer par `--data-dir tmp_path`
- [x] Fixture `isolated_home` : HOME redirigé vers un dossier temporaire pour tous les tests
- [x] `block_socket` intégrée au point d'entrée `scientia.cli.entrypoint:run` (script `scientia` et `python -m scientia`) ; `main()` reste sans blocage pour les tests
- [x] Vérifier le premier run GitHub Actions — compte déverrouillé par le support GitHub (coupon expiré) ; CI verte sur 3.11 et 3.14 le 14 décembre 2026 avec `checkout@v7` et `setup-python@v7` (Node 24)
- [x] Script local de contrôle `scripts/check.sh` (ruff, mypy, pytest)
- [x] `guard_network` documentée et testée (`tests/unit/test_offline.py`) ; aucun accès réseau n'existe dans `src` (vérifié le 2026-12-14)
- [ ] Récupération de pages web : la connexion réelle (`build_opener`) a été validée à la main mais n'est pas couverte par les tests automatiques
- [ ] `web fetch` renvoie le HTML brut (scripts et styles compris) : extraire le texte visible avant toute intégration à la recherche ou aux citations
- [ ] `--online` : `block_socket` étant irréversible dans le processus, il n'est pas appelé pour cette commande ; la protection repose sur la liste de domaines et les contrôles de `fetch_page`
- [ ] Acquisition : conserver le statut d'accès (`green`, `bronze`, `hybrid`) et la licence quand elle est connue ; une licence absente signifie des droits de réutilisation non précisés
- [x] `scientia acquire download --timeout SECONDES` : délai configurable, défaut `PDF_TIMEOUT` (60 s), valeur positive et finie exigée
- [x] Embeddings : modèle local `paraphrase-multilingual-MiniLM-L12-v2` (FastEmbed, ONNX, CPU, 384 dimensions) ; fragments de 350 caractères pour rester sous sa limite de 128 jetons ; modèle enregistré par fragment (`embedding_model`) ; backend `hash` réservé aux tests
- [x] Modèle d'embeddings : `scientia models fetch --online` le télécharge dans `<data_dir>/models/fastembed` (permission `models:download`, refusé hors ligne) ; le chargement ultérieur reste local (`local_files_only`)
- [ ] Recherche : similarité cosinus calculée en Python sur tous les fragments ; à revoir quand la bibliothèque grandit
- [x] Extraction : en-têtes courants et numéros de page retirés avant concaténation (`ingest/headers.py`, règles sur première/dernière ligne de page) ; validé sur le livre Deffner et Campbell (50 fragments à en-tête de chapitre et 46 à en-tête de section ramenés à 0, 1028 → 1012 fragments)
- [ ] Extraction : avertissements `fontTools` de pypdf sur des polices Mathematica (sans effet constaté sur les extraits contrôlés) ; légendes et pieds de page sans numéro non traités
- [x] Réponses `ask` : le meilleur fragment est étendu à ses voisins (précédent et suivant) fusionnés sur leur recouvrement (`chat/context.py`, fenêtre 1, recouvrement minimal 20 caractères), extrait marqué par « … » (`chat/excerpt.py`) ; validé sur le livre Deffner et Campbell
- [x] Réponses `ask` : citations alignées sur le passage affiché (fragment principal avec son score, voisins marqués « contexte » sans score ; `AnswerCitation.score` optionnel)
- [ ] Réponses `ask` : le texte reste un extrait brut du livre, sans formulation de réponse ; les équations extraites du PDF sont éclatées sur plusieurs lignes
- [x] Génération locale, bases : détection du matériel et profils de modèles (`chat/profiles.py`, Qwen2.5 1,5B et 3B) ; `scientia models recommend` ; `scientia models fetch --online --profile` (`chat/generation_models.py`, cache `<data_dir>/models/generation`) ; téléchargements réels effectués (1,5B d'environ 1,1 Go ; 3B de 2,10 Go)
- [x] Génération : `chat/generation.py` (backend `llama-cpp-python`, repli « aucun » si moteur ou GGUF absent, profil forçable par `SCIENTIA_GENERATION_MODEL`) ; extra `generation` ; installation : `pip install --only-binary=:all: llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu` (roue 0.3.38 disponible pour Python 3.14) ; mesure : 13,8 s pour une réponse d'une phrase, chargement compris, 16 cœurs sans GPU
- [x] `ask` ancré : prompt du passage seul, refus « Information non vérifiable », permission `chat:generate`, option `--extract`, repli sur l'extrait en cas d'échec
- [x] Récupération : avec génération, `ask` transmet jusqu'à `--limit` passages distincts (`select_passages`, recouvrements écartés, 3600 caractères au plus) ; constat sur Jarzynski : les fragments de la définition sont dans les 15 premiers mais pas en tête
- [x] Récupération hybride : migration 17 (index FTS5 `chunks_fts` synchronisé par déclencheurs, accents ignorés) ; `search/lexical.py` (BM25 sur les mots de 4 lettres ou plus) ; fusion RRF (k = 60, 50 candidats) dans `search_chunks`, désactivable par `hybrid=False` ; `score` reste la similarité cosinus
- [x] Récupération : `select_passages` écarte les fragments de bibliographie (`is_reference_chunk`, au moins deux marqueurs `Phys. Rev.`, `arXiv:` ou volume:page) ; constat : BM25 seul plaçait une référence en tête pour Jarzynski
- [x] Récupération : bancs `scripts/eval_retrieval.py` et `scripts/eval_context.py` (13 questions, `eval/retrieval.json`) ; avec génération, le contexte devient 6 passages d'un fragment (`GENERATION_PASSAGES`, `GENERATION_WINDOW = 0`) : couverture du bon passage 0,62 → 0,85 avec un contexte plus court (8 passages : 0,92) ; le poids RRF du lexical (`lexical_weight`) reste à 1,0, écarts non significatifs ; non couvert : fluctuation intégral, chaleur stochastique ; qualité de la réponse du modèle 1,5 B sur fragments isolés à évaluer ; le repli sur extrait n'a plus qu'un fragment
- [x] Reclassement : `search/rerank.py` (`BAAI/bge-reranker-v2-m3-int8`, 0,57 Go, téléchargé par `models fetch --reranker`, désactivable par `SCIENTIA_RERANKER=none`) ; `ask` reclasse les 12 premiers candidats hors références puis libère l'encodeur avant la génération (4 passages d'un fragment) ; sur le banc de 13 questions : MRR 0,44 → 0,90, couverture du contexte 0,62 → 1,00 avec 24 candidats (0,92 avec 12), 0,5 s par candidat sur CPU, pic mémoire 1,7 Go avec les embeddings
- [x] Génération : repli vers le modèle téléchargé compatible quand aucun modèle n'est demandé ; seuil mémoire du 3B abaissé de 4300 à 4000 Mio après mesure (3B chargé : environ 1,33 Go disponibles et 146 Mo de swap, machine utilisable mais serrée)
- [x] Threads de génération : cœurs physiques par défaut (lecture de `/proc/cpuinfo`, 8 sur 16 logiques sur la machine de développement), surcharge par `SCIENTIA_GENERATION_THREADS` ; `answer_in_conversation` transmet génération et reclasseur, et `release_reranker=False` garde le reclasseur chargé
- [ ] Récupération : refus fondé sur le score de reclassement (seuil à calibrer avec des questions hors corpus) ; la phrase inventée sur la chaleur stochastique venait d'un contexte sans réponse, ce que la fenêtre de contexte à 1 corrige pour ce cas ; `MAX_CONTEXT_CHARS` à dériver de `context_tokens` ; requête lexicale non traduite ; chargements répétés (embeddings 700 Mo, reclasseur 6,5 s, génération) : processus persistant à envisager
- [ ] Génération : `answer_in_conversation` et les commandes de chat n'utilisent pas encore le moteur ; qualité du modèle 1,5B à évaluer sur des questions réelles ; pas d'affichage progressif ; la détection du refus repose sur le marqueur textuel ; passage tronqué selon `context_tokens` non implémenté
- [ ] Génération : libérer le modèle d'embeddings avant de charger le modèle de langage (RAM limitée)
- [ ] Génération : backend alternatif par serveur local compatible OpenAI (Ollama, serveur `llama.cpp`), qui exige d'autoriser `localhost` dans la garde réseau hors ligne
- [ ] Profils : seuils de mémoire estimés (1,5B : 2300 Mio, 3B : 4300 Mio) à valider par mesure ; catalogue limité à deux modèles, à étendre après vérification des fichiers GGUF (certains sont fractionnés) ; pas de détection GPU ; pas de vérification d'intégrité des fichiers téléchargés ni de commande pour lister les modèles présents
- [x] Découpage modulable : chaque backend d'embeddings déclare `max_tokens` ; `chunk_settings` (`ingest/indexing.py`) en déduit taille (2,75 caractères par jeton, plafond 1500) et recouvrement (20 %) ; MiniLM reste à 350 et 70
- [x] Index par modèle d'embeddings : migration 16 (`UNIQUE (document_id, embedding_model, chunk_index)`) ; `ingest/reindex.py` détecte les documents sans index pour le modèle courant, les réindexe automatiquement dans `search_chunks` (message sur stderr, permissions requises) ; `scientia ingest reindex-all [--check] [--purge-other]`
- [ ] Réindexation : un changement de `CHARS_PER_TOKEN` ou de découpage sans changement de modèle n'est pas détecté ; la réindexation automatique bloque `ask` (environ 49 s par document de 1000 fragments) ; un document dont l'extraction échoue est retenté et signalé à chaque recherche ; `--purge-other` peut orpheliner des identifiants de fragments déjà cités ; embeddings stockés en JSON (environ 8 Mo par document et par modèle), BLOB à envisager
- [ ] Contexte des réponses : `DEFAULT_WINDOW = 1` figé dans `chat/context.py` ; dériver le nombre de fragments voisins de la fenêtre de contexte (`context_tokens`) du modèle de génération
- [ ] `acquire stage` : si l'ajout à la salle d'attente échoue après l'import du document, un nouvel essai est refusé comme doublon (cas rare, non traité)
- [ ] Bibliothèque : la table `documents` n'a ni DOI ni année ; extraire ces métadonnées à l'import pour fiabiliser la détection des doublons
- [ ] `web find` : examiner les autres emplacements ouverts (`locations`) pour les livres sans PDF direct
- [x] `pyproject.toml` : `readme = "README.md"` : README.md créé
- [x] Licence AGPL-3.0-only : fichier `LICENSE` ajouté, `project.license` en SPDX, `setuptools>=77`
- [x] Accord de contribution : DCO (`Signed-off-by`, voir `CONTRIBUTING.md`), décidé le 14 décembre 2026 ; le code externe reste sous AGPL-3.0-only et son auteur garde son copyright
- [ ] Double licence : impossible sur le code externe sous DCO sans l'accord de chaque contributeur ; à trancher (CLA) avant d'accepter la première contribution si elle reste envisagée
- [ ] Reconstruire `domains` pour que `created_at` ait un défaut `CURRENT_TIMESTAMP` (défaut actuel : chaîne vide)
- [x] Migrer les tables créées à la demande (terminé ; faits : `tags`, `projects`, `audit_events`, `local_models`, `scientific_claims`, `conversations`, `ingestion_queue`, `document_chunks`, `import_errors`, `document_versions`, `document_history`, colonne `indexing_status`) vers des migrations versionnées
- [x] Portabilité Windows/macOS : répertoire de données par système, test d'isolation du profil corrigé (`test_default_config_never_uses_real_home` vérifie désormais `Path.home()` isolé), CI verte sur les 3 systèmes
- [ ] Durée de pytest sous Windows : 104 s pour 303 tests (Linux : environ 3 s) ; mypy et l'installation sont normaux. Mesurer avec `--durations=15` ; piste : dossier temporaire sur `C:` ou fsync SQLite

---

## Cartographie du module citations

Le module `src/scientia/citations/citations.py` est l’implémentation unique des citations. Ne pas créer de module parallèle tel que `records.py`.

| Fonction | Rôle | Tests |
|---|---|---|
| `create_citation` | Crée une citation liée à un document, avec une page optionnelle | `test_citations.py` |
| `list_citations` | Liste les citations, avec filtres `document_id` et `query` | `test_citations.py` |
| `count_citations` | Compte les citations, avec filtres `document_id` et `query` | `test_citations.py` |
| `get_citation` | Récupère une citation par identifiant | `test_citations.py` |
| `update_citation` | Met à jour la page d’une citation | `test_citations.py` |
| `delete_citation` | Supprime une citation par identifiant | `test_citations.py` |
| `export_citations_bibtex` | Exporte une liste de citations au format BibTeX | `test_citations.py` |

Commandes CLI associées :

| Commande | Rôle | Tests |
|---|---|---|
| `scientia citation create` | Crée une citation | `test_cli.py` |
| `scientia citation list` | Liste les citations, avec filtre `--document-id` | `test_cli.py` |
| `scientia citation show` | Affiche une citation | `test_cli.py` |
| `scientia citation update` | Met à jour la page | `test_cli.py` |
| `scientia citation delete` | Supprime une citation | `test_cli.py` |
| `scientia citation export` | Exporte une citation existante en BibTeX | `test_cli.py` |
| `scientia citation export-all` | Exporte toutes les citations en BibTeX | `test_cli.py` |
| `scientia citation count` | Compte les citations, avec filtres `--document-id` et `--query` | `test_cli.py` |

Règle de vérification avant toute nouvelle fonctionnalité citations :

1. Vérifier si la fonction existe déjà dans `src/scientia/citations/citations.py`.
2. Vérifier les tests existants dans `tests/unit/test_citations.py`.
3. Vérifier les commandes CLI existantes dans `src/scientia/cli/main.py` et `tests/unit/test_cli.py`.
4. Mettre à jour cette cartographie dans la même micro-tâche que le code.

---

## Cartographie du module bibliothèque

Le module `src/scientia/library/` est l’implémentation unique de la gestion documentaire. Ne pas créer de module parallèle pour l’import, la recherche, les versions, l’archivage, les erreurs d’import ou les aperçus.

### `src/scientia/library/documents.py`

| Fonction ou classe | Rôle | Tests |
|---|---|---|
| `ImportedDocument` | Représente un document importé | `test_documents.py` |
| `compute_file_hash` | Calcule l’empreinte stable d’un fichier | `test_documents.py` |
| `detect_file_type` | Détecte le type de fichier | `test_documents.py` |
| `import_document` | Importe un fichier et crée un document | `test_documents.py` |
| `list_documents` | Liste les documents | `test_documents.py` |
| `search_documents` | Recherche et filtre les documents | `test_documents.py` |
| `DocumentMetadata` | Regroupe les métadonnées et domaines d’un document | `test_documents.py` |
| `get_document_metadata` | Récupère les métadonnées et domaines | `test_documents.py` |
| `ensure_indexing_status_column` | Garantit la colonne de statut d’indexation | `test_documents.py` |
| `get_indexing_status` | Récupère le statut d’indexation | `test_documents.py` |
| `update_indexing_status` | Met à jour le statut d’indexation | `test_documents.py` |
| `ImportBatch` | Représente un lot d’import | `test_documents.py` |
| `import_documents` | Importe plusieurs fichiers en ignorant les doublons | `test_documents.py` |
| `import_directory` | Importe tous les fichiers d’un répertoire | `test_documents.py` |
| `archive_document` | Archive un document | `test_documents.py` |
| `delete_document` | Supprime un document | `test_documents.py` |
| `DocumentEvent` | Représente un événement d’historique | `test_documents.py` |
| `DocumentVersion` | Représente une version de document | `test_documents.py` |
| `ensure_document_versions_table` | Garantit la table des versions | `test_documents.py` |
| `add_document_version` | Ajoute une version de document | `test_documents.py` |
| `list_document_versions` | Liste les versions d’un document | `test_documents.py` |
| `ensure_document_history_table` | Garantit la table d’historique | `test_documents.py` |
| `record_document_event` | Enregistre un événement d’historique | `test_documents.py` |
| `get_document_history` | Récupère l’historique d’un document | `test_documents.py` |

### Autres modules de la bibliothèque

| Module | Fonction ou classe | Rôle |
|---|---|---|
| `drop_import.py` | `DropImportResult` | Résultat d’un import par dépôt de fichiers |
| `drop_import.py` | `import_dropped_paths` | Importe des chemins déposés |
| `import_errors.py` | `ImportErrorRecord` | Représente une erreur d’import |
| `import_errors.py` | `ensure_import_errors_table` | Garantit la table des erreurs d’import |
| `import_errors.py` | `record_import_error` | Enregistre une erreur d’import |
| `import_errors.py` | `list_import_errors` | Liste les erreurs d’import |
| `preview.py` | `PdfPreview` | Représente un aperçu PDF |
| `preview.py` | `prepare_pdf_preview` | Prépare un aperçu PDF |

### Commandes CLI existantes

| Commande | Rôle | Tests |
|---|---|---|
| `scientia document import` | Importe un document | `test_cli.py` |
| `scientia document list` | Liste ou recherche les documents | `test_cli.py` |
| `scientia document show` | Affiche les métadonnées | `test_cli.py` |
| `scientia document history` | Affiche l’historique | `test_cli.py` |
| `scientia document assign-domains` | Remplace les domaines assignés | `test_cli.py` |
| `scientia document domains` | Affiche les domaines assignés | `test_cli.py` |
| `scientia document archive` | Archive un document | `test_cli.py` |
| `scientia document delete` | Supprime un document | `test_cli.py` |
| `scientia document versions` | Affiche les versions d'un document | `test_cli.py` |
| `scientia document add-version` | Ajoute une version à un document | `test_cli.py` |
| `scientia web fetch` | Récupère le texte d'une page web autorisée (hors ligne par défaut, `--online` requis) | `test_cli_web_fetch.py` |
| `scientia document import-dir` | Importe un répertoire et signale les fichiers ignorés | `test_cli.py` |
| `scientia document import-errors` | Liste les erreurs d'import enregistrées | `test_cli.py` |

### Règle de vérification

Avant toute nouvelle fonctionnalité bibliothèque :

1. Vérifier si la fonction existe déjà dans `src/scientia/library/documents.py`, `drop_import.py`, `import_errors.py` ou `preview.py`.
2. Vérifier les tests existants dans `tests/unit/test_documents.py`.
3. Vérifier les commandes CLI existantes dans `src/scientia/cli/main.py` et `tests/unit/test_cli.py`.
4. Mettre à jour cette cartographie dans la même micro-tâche que le code.

---

## Politique de tests

- Tests unitaires pour chaque module.
- Tests d’intégration pour les parcours multi-modules.
- Tests end-to-end pour les parcours critiques.
- Tests RAG : retrieval, fidélité, refus et citations.
- Tests scientifiques : maths, physique, chimie, biologie, électronique, astronomie.
- Tests de sécurité, confidentialité, performance et régression.
- Aucune brique n’est marquée `VALIDÉ` si ses tests ne passent pas.

---

## Acquisition de documents (conçu, non implémenté)

**But :** à partir d'un sujet, proposer les ouvrages et articles de référence, indiquer lesquels sont déjà dans la bibliothèque, lesquels manquent et lesquels peuvent être récupérés légalement, puis conseiller la recherche et l'ajout.

**Règles :**
- Sources légales uniquement : accès ouvert (OpenAlex et ses liens d'accès ouvert), domaine public, dépôts institutionnels. Aucun téléchargement depuis des bibliothèques fantômes (par exemple Anna's Archive).
- Aucun accès réseau sans `--online`, sans permission `web:fetch` et sans domaine explicitement autorisé.
- Aucun document n'entre en bibliothèque sans passer par la salle d'attente.
- Un ouvrage sous droit d'auteur sans version ouverte reste dans la liste « à acquérir » (achat, prêt en bibliothèque), sans lien de téléchargement.

**Liste de suggestions (table `acquisition_candidates`, migration à créer) :** titre, auteurs, année, type (article, livre), DOI, source, nombre de citations, licence, URL ouverte éventuelle, domaine de taxonomie, statut, note, date de suggestion.

**Statuts :** `suggéré`, `déjà en bibliothèque`, `ouvert disponible`, `à acquérir`, `téléchargé`, `en attente`, `refusé`.

**Détection des doublons :** DOI d'abord, puis titre normalisé et année, puis SHA-256 après téléchargement.

**Décisions ouvertes :**
- Sources de livres complets à valider une par une avant de les autoriser (Project Gutenberg, Internet Archive, DOAB, OAPEN).
- Clé API OpenAlex facultative : à prévoir dans la configuration.
- Dépendance éventuelle pour lire les EPUB, ou analyse avec la bibliothèque standard.

---

## Prochaine micro-tâche

Analyser les cas 4 et 8 du banc de génération (lire les passages envoyés au modèle pour savoir si le défaut vient du contexte ou de la formulation), puis ajouter `chat repl`.

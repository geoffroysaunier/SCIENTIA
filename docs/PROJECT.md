# Projet SCIENTIA

> Encyclopédie scientifique locale, open source, portable et auditable. Elle indexe des documents (PDF, notes), répond avec des sources vérifiables, calcule, gère des projets techniques et ne s'enrichit que par validation humaine.

**Date de sauvegarde :** 2026-11-30  
**Statut global :** `EN DÉVELOPPEMENT` — Brique 1 en cours  
**Environnement :** WSL Ubuntu 26.04 · Python 3.14 · `.venv` · pytest · Git  
**Chemin :** `~/PROJECTS/SCIENTIA` · Roadmap : `docs/PROJECT.md`  
**Légende :** `[ ]` à faire · `[~]` en cours / à confirmer · `[x]` validé · `[!]` bloqué · `[-]` reporté

---

## 0. Reprise rapide

### État
- 3 tests validés : `config`, `logging`, `events` (`3 passed`).
- `database.py` et `test_database.py` fournis, **à confirmer** (`6 passed` attendu).
- Reste : permissions, mode hors ligne, validation manuelle de la brique 1.

### Prompt de reprise
```text
Reprise SCIENTIA. Lis docs/PROJECT.md.
Brique 1 en cours. Prochaine micro-tâche : [SQLite à confirmer / Permissions et mode hors ligne].
Format : fichiers, commandes, résultat pytest, lignes PROJECT.md à cocher, commit.
```

### Règles de collaboration
- Une micro-tâche par message.
- Réponse = fichiers, commandes, résultat pytest attendu, cases à cocher, commit.
- En cas d'erreur : coller uniquement l'erreur complète.
- Pas d'explication longue sauf demande (`explique`).
- `docs/PROJECT.md` est la source de vérité.

---

## 1. Principes non négociables

- [x] 100 % open source.
- [x] Fonctionnement local, sans cloud obligatoire.
- [x] Aucune donnée ne quitte la machine sans action explicite.
- [x] Toute réponse factuelle est liée à une source identifiable.
- [x] Sans source suffisante : « information non vérifiable ».
- [x] L'agent n'écrit jamais directement dans la base validée.
- [x] Toute fiche ou correction générée par l'IA est d'abord un brouillon.
- [x] Calculs faits ou vérifiés par un moteur dédié (SymPy / NumPy / SciPy).
- [x] Domaines scientifiques ouverts et extensibles (médecine, astronomie, etc.).
- [x] Modules indépendants, testables et remplaçables.

---

## 2. Décisions techniques

| Élément | Choix | Statut |
|---|---|---|
| Architecture | Monolithe modulaire | [x] Décidé |
| Langage | Python | [x] Décidé |
| Tests | pytest + `tmp_path` | [x] Décidé |
| Base locale | SQLite | [x] Décidé |
| Modèles locaux | Ollama | [~] Prévu |
| Recherche lexicale | SQLite FTS5 | [~] Prévu |
| Recherche vectorielle | LanceDB ou Qdrant | [ ] À choisir |
| Extraction PDF | PyMuPDF / pdfplumber | [~] Prévu |
| OCR | Tesseract | [~] Prévu |
| Calculs | SymPy, NumPy, SciPy | [~] Prévu |
| Interface | Svelte ou React + Tauri | [ ] À choisir |
| Licence | MIT ou Apache-2.0 | [ ] À choisir |

---

## 3. Environnement de développement

- [x] WSL Ubuntu 26.04
- [x] Python 3.14 + `.venv`
- [x] `pyproject.toml`
- [x] pytest opérationnel
- [x] Git initialisé + identité configurée
- [x] `.gitignore`
- [x] Projet dans le système de fichiers Linux de WSL
- [ ] ruff + mypy
- [ ] CI GitHub Actions

```bash
cd ~/PROJECTS/SCIENTIA
source .venv/bin/activate
pytest
```

---

## 4. Règles de développement

- Une brique = un module, une API, des tests, une documentation.
- Code dans `src/scientia/<module>/`, tests dans `tests/`.
- Pas de brique `VALIDÉ` sans tests verts **et** validation humaine.
- Données de test fictives ; jamais de documents personnels.
- Les modifications de l'IA sont des propositions, jamais des écritures directes.

### Definition of Done
- [ ] Tests unitaires verts
- [ ] Tests d'intégration verts
- [ ] Tests end-to-end critiques verts
- [ ] Documentation à jour
- [ ] Fonctionne hors ligne si requis
- [ ] Aucune régression
- [ ] Données exportables
- [ ] Validation manuelle
- [ ] Statut passé à `VALIDÉ`

---

## 5. Architecture

```text
SCIENTIA/
├── docs/
│   └── PROJECT.md
├── plugins/
├── scripts/
├── src/scientia/
│   ├── core/        library/    ingest/     search/
│   ├── llm/         chat/       validation/ taxonomy/
│   ├── projects/    compute/    ide/        web/
├── tests/
│   ├── unit/  integration/  rag/  scientific/  e2e/  performance/
├── pyproject.toml
├── README.md
└── .gitignore
```

### Interface cible
- Colonne gauche : prompt permanent, modèle, périmètre, file de tâches.
- Colonne centrale : conversation, réponses, citations cliquables, aperçu du passage.
- Colonne droite : arborescence documentaire, salle d'attente, domaines.

---

## 6. Phase 0 — Cadrage

### 6.1 Produit
- [x] Vision du projet
- [x] Nom : SCIENTIA
- [x] Dépôt Git initialisé
- [ ] Licence définitive
- [ ] Dépôt distant (GitHub / GitLab / Codeberg)

### 6.2 MVP
- [ ] Import PDF par glisser-déposer
- [ ] Arborescence documentaire
- [ ] Salle d'attente
- [ ] Extraction du texte
- [ ] Indexation locale
- [ ] Prompt permanent
- [ ] Réponse avec citations page/passage
- [ ] Refus si non sourcé
- [ ] Fonctionnement hors ligne

### 6.3 Règles de fiabilité
- [ ] Niveaux de source (primaire, référence, cours, note personnelle)
- [ ] Statuts de connaissance (proposé, en révision, validé, rejeté, archivé)
- [ ] Citations obligatoires
- [ ] Gestion des contradictions
- [ ] Calculs vérifiables
- [ ] Confidentialité

---

## 7. Phase 1 — Socle technique

### 7.1 Initialisation
- [x] Structure du dépôt
- [x] `pyproject.toml`
- [x] Environnement virtuel
- [x] pytest configuré
- [x] Premier test unitaire
- [x] Git + identité + `.gitignore`
- [ ] Premier commit confirmé
- [ ] ruff + mypy
- [ ] CI

### 7.2 Noyau `core`
- [x] Module `core`
- [x] Configuration locale (`AppConfig`, `default_config()`)
- [x] Tests de configuration
- [x] Créer la journalisation
- [x] Créer les tests de journalisation
- [x] Créer le bus d'événements
- [x] Créer les tests du bus d'événements
- [~] Base SQLite (`database.py` fourni, à confirmer)
- [~] Tests de base de données (`test_database.py` fourni, à confirmer : `6 passed`)
- [ ] Migrations versionnées
- [ ] Système de permissions (refus par défaut)
- [ ] Mode hors ligne strict
- [ ] Tests de permissions et hors ligne

### 7.3 Stockage local
- [~] Schéma initial : `documents`, `passages`, `domains`, `document_domains`
- [ ] Conversations et messages
- [ ] Sources et citations
- [ ] Statuts de validation
- [ ] Sauvegarde et export

### Brique 1 — Suivi détaillé

| Élément | Statut | Test | Commentaire |
|---|---|---|---|
| Structure du projet | [x] Validé | vérifié | `src/`, `tests/`, `docs/`, `plugins/`, `scripts/` |
| Environnement virtuel | [x] Validé | vérifié | Python 3.14 |
| `pyproject.toml` | [x] Validé | `pip install -e ".[dev]"` | Projet installable |
| pytest | [x] Validé | `pytest` | 3 passed |
| Git / `.gitignore` | [x] Validé | `git status` | Identité configurée |
| Configuration locale | [x] Validé | `test_config.py` | |
| Journalisation | [x] Validé | `test_logging.py` | `scientia.log` |
| Bus d'événements | [x] Validé | `test_events.py` | publish / subscribe |
| Base SQLite | [~] À confirmer | `test_database.py` | 3 tests, 6 passed attendu |
| Permissions | [ ] À faire | `test_permissions.py` | Refus par défaut |
| Mode hors ligne | [ ] À faire | `test_offline.py` | Aucun appel réseau |

**Critères de validation de la brique 1**
- [x] pytest passe sur config, logging, events
- [x] Journaux écrits dans un fichier local
- [x] Événements délivrés aux abonnés
- [ ] Base SQLite créée, testée, contrainte d'unicité du hash
- [ ] Permissions : refus par défaut
- [ ] Mode hors ligne bloquant
- [ ] Validation manuelle

---

## 8. Phase 2 — Bibliothèque documentaire

### 8.1 Gestion des documents
- [ ] Import fichier / plusieurs fichiers / dossier
- [ ] Détection du type, hash, doublons
- [ ] Versions, archivage, historique

### 8.2 Arborescence et classification
- [ ] Domaines, sous-domaines, étiquettes libres
- [ ] Multi-classification
- [ ] Renommer, fusionner, supprimer
- [ ] Classification proposée, correction humaine, historique

### 8.3 Interface
- [ ] Arborescence, recherche, filtres
- [ ] Aperçu PDF, métadonnées, statut d'indexation
- [ ] Drag-and-drop, erreurs d'import

---

## 9. Phase 3 — Salle d'attente

### 9.1 File d'import
- [ ] Zone de dépôt, fichiers en attente, progression
- [ ] Erreurs, relance, annulation, priorité, historique

### 9.2 Analyse automatique
- [ ] Type, titre, auteurs, date, DOI/ISBN, langue
- [ ] Domaine et mots-clés proposés, doublons

### 9.3 Validation humaine
- [ ] Accepter, modifier, rejeter, créer un domaine
- [ ] Enregistrer la décision
- [ ] Empêcher toute intégration non validée

---

## 10. Phase 4 — Extraction et indexation

### 10.1 Extraction PDF
- [ ] Texte, pages, sections, métadonnées
- [ ] Tableaux, figures, équations
- [ ] OCR pour PDF scannés
- [ ] Pages illisibles signalées

### 10.2 Découpage
- [ ] Par sections / paragraphes, chevauchement
- [ ] Page et section conservées
- [ ] Formules et tableaux non coupés
- [ ] Références bibliographiques détectées

### 10.3 Index
- [ ] Lexical, vectoriel, hybride
- [ ] Filtres domaine / statut / type
- [ ] Citations précises
- [ ] Mesure de qualité

---

## 11. Phase 5 — Modèles IA locaux

### 11.1 Modèles
- [ ] Ollama, liste des modèles, sélection, streaming
- [ ] Gestion des erreurs, changement à chaud, mesure mémoire

### 11.2 Embeddings
- [ ] Modèle local, génération, stockage
- [ ] Mise à jour et reconstruction de l'index

### 11.3 Garde-fous
- [ ] Prompt système strict
- [ ] Citations obligatoires
- [ ] Distinction fait / déduction / hypothèse / inconnu
- [ ] Modes « sources uniquement », pédagogique, critique
- [ ] Boutons « montrer les sources » et « vérifier cette affirmation »

---

## 12. Phase 6 — Chat scientifique

### 12.1 Interface
- [ ] Trois colonnes, prompt permanent à gauche
- [ ] Historique, conversations multiples, export

### 12.2 Réponses sourcées
- [ ] Citations cliquables, passage affiché, surlignage PDF
- [ ] Niveau de fiabilité, sources non retenues

### 12.3 Sélection → question
- [ ] Expliquer, reformuler, traduire, vérifier
- [ ] Convertir en équation, comparer, créer une note

---

## 13. Phase 7 — Fiabilité scientifique

### 13.1 Base validée
- [ ] Fiches de connaissances distinctes des documents
- [ ] Brouillon → relecture → validé / rejeté
- [ ] Historique et rejet motivé

### 13.2 Traçabilité
- [ ] Journal : questions, sources, réponses, décisions
- [ ] Export d'audit, audit d'une réponse

### 13.3 Contradictions
- [ ] Comparaison de sources, conditions de validité
- [ ] Tâche de vérification, marquage « contesté »

---

## 14. Phase 8 — Calculs et sciences

### 14.1 Moteur de calcul
- [ ] SymPy, NumPy, SciPy
- [ ] Équations, dérivées, intégrales
- [ ] Unités et ordres de grandeur
- [ ] Étapes de calcul

### 14.2 Fiches
- [ ] Concept, formule, constante, composant, molécule
- [ ] Procédure, pathologie, mission spatiale, méthode expérimentale

### 14.3 Domaines ouverts
- [ ] Domaines de départ : mathématiques, physique, chimie, biologie, mécanique, électronique
- [ ] Extensions : médecine, astronomie, informatique, géologie, environnement, ingénierie
- [ ] Domaines personnalisés et ontologies externes (arXiv, MSC, MeSH, PhySH)

---

## 15. Phase 9 — Projets et notes

- [ ] Projets : documents, notes, tâches, hypothèses, décisions, export
- [ ] Notes Markdown + LaTeX, liens, annotations PDF, graphe de connaissances
- [ ] Bibliographie : DOI, ISBN, arXiv, PubMed, BibTeX, CSL-JSON

---

## 16. Phase 10 — IDE et exécution

- [ ] Éditeur léger multi-langage (Python, C/C++, Julia, R, Octave, LaTeX, Markdown, Verilog/VHDL)
- [ ] Exécution locale, console, graphiques, tableaux
- [ ] Lien code-science : unités, sources, rejouer un calcul, notebook

---

## 17. Phase 11 — Recherche web contrôlée

- [ ] Connecteurs : arXiv, PubMed, OpenAlex, Crossref, HAL, NIST, BIPM, constructeurs
- [ ] Liste blanche configurable
- [ ] Téléchargement, métadonnées, doublons, licence
- [ ] Envoi en salle d'attente (jamais d'intégration directe)
- [ ] Veille : alertes, revue hebdomadaire

---

## 18. Phase 12 — Plugins

- [ ] Manifeste, permissions, isolation, installation, mise à jour
- [ ] Plugins : arXiv, PubMed, OpenAlex, Zotero, Obsidian, LaTeX, BibTeX, SymPy, unités

---

## 19. Phase 13 — Qualité, portabilité, diffusion

- [ ] Tests complets, non-hallucination, performance
- [ ] Documentation développeur et utilisateur
- [ ] Dossier portable Linux / Windows / macOS
- [ ] Export / import bibliothèque et projets
- [ ] README, contribution, sécurité, confidentialité, releases

---

## 20. Politique de tests

| Famille | Contenu |
|---|---|
| Unitaires | Fonctions et classes isolées |
| Intégration | Import → extraction → indexation → recherche |
| End-to-end | Déposer un PDF, poser une question, obtenir une citation |
| RAG | Recall@5 ≥ 90 %, fidélité ≥ 95 %, refus correct ≥ 95 %, citations ≥ 98 % |
| Scientifiques | Maths, physique, chimie, biologie, électronique, astronomie |
| Sécurité | Hors ligne, permissions, plugins isolés |
| Performance | Import, recherche, démarrage, mémoire |
| Régression | Suite complète à chaque commit |

Corpus de test : `tests/rag/corpus/` (documents fictifs, questions, réponses et sources attendues, cas négatifs).

Aucune brique `VALIDÉ` si ses tests ne passent pas.

---

## 21. Jalons

| Jalon | Critère | Statut |
|---|---|---|
| J1 — Socle | Config, logs, événements, SQLite, permissions, hors ligne | [~] En cours |
| J2 — Bibliothèque | Import, classement, recherche d'un PDF | [ ] |
| J3 — Salle d'attente | PDF analysé, en attente de validation | [ ] |
| J4 — Indexation | Les bons passages sont retrouvés | [ ] |
| J5 — Chat sourcé | Citations cliquables | [ ] |
| J6 — Hors ligne | Tout fonctionne sans Internet | [ ] |
| J7 — Validation | Aucune fiche IA validée sans relecture | [ ] |
| J8 — Calculs | Calcul vérifiable et traçable | [ ] |
| J9 — Projets | Documents, notes, calculs, sources reliés | [ ] |
| J10 — IDE | Code exécuté et relié à une source | [ ] |
| J11 — Web | Source fiable trouvée, importée, indexée | [ ] |
| J12 — Plugins | Capacité ajoutée sans toucher au noyau | [ ] |
| J13 — Portable | Export, déplacement, relance | [ ] |

---

## 22. Journal de session

### Session 1 — 2026-11-30
- [x] Cadrage, architecture modulaire, interface trois colonnes
- [x] Environnement WSL, Python, pytest, Git
- [x] `config`, `logging`, `events` + 3 tests verts
- [~] `database.py` + `test_database.py` fournis, à lancer
- [ ] Permissions, mode hors ligne

---

## 23. Prochaines actions

1. Lancer `pytest` après `database.py` : attendu `6 passed`.
2. `git add . && git commit -m "feat(core): add sqlite database schema with tests"`
3. Cocher SQLite dans la section 7.2 et le tableau de suivi.
4. Brique 1.2 — Permissions (refus par défaut).
5. Brique 1.2 — Mode hors ligne strict.
6. Validation manuelle, puis passage à la Phase 2.

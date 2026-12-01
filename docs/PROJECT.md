# Projet SCIENTIA

> Encyclopédie scientifique locale, open source, portable et auditable.

**Date de mise à jour :** 2026-12-01  
**Statut global :** Socle fonctionnel — développement modulaire en cours  
**Environnement :** WSL Ubuntu 26.04 · Python 3.14 · `.venv` · pytest · Git  
**Chemin :** `~/PROJECTS/SCIENTIA`  
**Tests actuels :** 181 passed  

**Légende :**  
- `[ ]` à faire  
- `[~]` en cours / partiellement implémenté  
- `[x]` implémenté et testé  
- `[!]` bloqué  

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
- [ ] ruff
- [ ] mypy
- [ ] CI GitHub Actions

```bash
cd ~/PROJECTS/SCIENTIA
source .venv/bin/activate
pytest -q
```

---

## Règles de développement

- Une brique = un module, une API, des tests et une documentation.
- Le code est placé dans `src/scientia/<module>/`.
- Les tests sont placés dans `tests/unit/`, puis complétés par des tests d’intégration et end-to-end.
- Une phase n’est marquée `[x]` que lorsque ses tests passent et que le résultat est confirmé.
- Les données de test sont fictives ; aucun document personnel n’est utilisé.
- Les propositions de l’IA restent des propositions : elles ne modifient jamais directement la base validée.

---

## État des modules

| Module | Rôle | Statut |
|---|---|---|
| `core` | Configuration, permissions, base SQLite, journalisation, événements | `[x]` |
| `library` | Documents, import, versions, archivage, métadonnées, recherche | `[x]` |
| `ingest` | Ingestion et préparation documentaire | `[~]` |
| `search` | Recherche documentaire et filtres | `[x]` |
| `taxonomy` | Domaines, étiquettes, classification, arborescence | `[x]` |
| `projects` | Projets et notes | `[x]` |
| `ide` | Validation syntaxique Python | `[~]` |
| `web` | Recherche web contrôlée par liste de domaines | `[~]` |
| `export` | Export Markdown des notes | `[x]` |
| `audit` | Journal d’événements d’audit | `[x]` |
| `cli` | Interface en ligne de commande minimale | `[x]` |
| `security` | Validation de chemins et prévention de traversée | `[x]` |
| `backup` | Sauvegarde et liste des sauvegardes de la base | `[x]` |
| `llm` | Modèles IA locaux | `[ ]` |
| `chat` | Chat scientifique | `[ ]` |
| `validation` | Fiabilité et validation scientifique | `[ ]` |
| `compute` | Calculs scientifiques vérifiés | `[ ]` |
| `plugins` | Extensions | `[ ]` |

---

## Architecture

```text
SCIENTIA/
├── docs/
│   └── PROJECT.md
├── plugins/
├── scripts/
├── src/scientia/
│   ├── audit/
│   ├── backup/
│   ├── cli/
│   ├── core/
│   ├── export/
│   ├── ide/
│   ├── ingest/
│   ├── library/
│   ├── projects/
│   ├── search/
│   ├── security/
│   ├── taxonomy/
│   └── web/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── rag/
│   ├── scientific/
│   ├── e2e/
│   └── performance/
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
- [x] Brique 1 validée fonctionnellement
- [ ] Migrations versionnées
- [ ] Conversations et messages
- [ ] Sources et citations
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
- [~] Ouvrir un aperçu PDF
- [x] Afficher les métadonnées
- [x] Afficher le statut d’indexation
- [~] Permettre le drag-and-drop
- [x] Afficher les erreurs d’import

---

## Feuille de route

### Socle et bibliothèque

- [x] Phase 3 — Salle d’attente
- [~] Phase 4 — Extraction et indexation
- [~] Phase 5 — Citations et export
- [~] Phase 6 — Sauvegardes
- [~] Phase 7 — Modèles IA locaux
- [~] Phase 8 — Chat scientifique
- [~] Phase 9 — Fiabilité scientifique
- [~] Phase 10 — Calculs et sciences

### Modules déjà implémentés

- [x] Phase 11 — Projets et notes
- [x] Phase 12 — IDE et validation syntaxique
- [x] Phase 13 — Recherche web contrôlée
- [x] Phase 14 — Export Markdown
- [x] Phase 15 — Auditabilité
- [x] Phase 16 — Interface locale
- [x] Phase 17 — Sécurité locale
- [x] Phase 18 — Sauvegarde de la base

### À venir

- [ ] Phase 19 — Plugins
- [ ] Phase 20 — Qualité, portabilité et diffusion
- [ ] Phase 21 — Interface graphique locale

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

## Prochaine étape

Reprendre la **Phase 3 — Salle d’attente** : compléter ou valider ce qui existe déjà, puis ajouter uniquement la micro-fonctionnalité suivante avec ses tests.

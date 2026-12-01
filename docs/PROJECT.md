# Projet SCIENTIA

> Encyclopédie scientifique locale, open source, portable et auditable.

**Date :** 2026-11-30  
**Statut global :** Brique 2 en cours  
**Environnement :** WSL Ubuntu 26.04 · Python 3.14 · `.venv` · pytest · Git  
**Chemin :** `~/PROJECTS/SCIENTIA`  
**Légende :** `[ ]` à faire · `[~]` en cours / à confirmer · `[x]` validé · `[!]` bloqué

---

## Principes non négociables

- [x] 100 % open source
- [x] Fonctionnement local, sans cloud obligatoire
- [x] Aucune donnée ne quitte la machine sans action explicite
- [x] Toute réponse factuelle est liée à une source identifiable
- [x] Sans source suffisante : « information non vérifiable »
- [x] L'agent n'écrit jamais directement dans la base validée
- [x] Toute fiche ou correction générée par l'IA est d'abord un brouillon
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
- [ ] ruff + mypy
- [ ] CI GitHub Actions

```bash
cd ~/PROJECTS/SCIENTIA
source .venv/bin/activate
pytest
```

---

## Règles de développement

- Une brique = un module, une API, des tests, une documentation.
- Code dans `src/scientia/<module>/`, tests dans `tests/`.
- Pas de brique `VALIDÉ` sans tests verts et validation humaine.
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

## Architecture

```text
SCIENTIA/
├── docs/
│   └── PROJECT.md
├── plugins/
├── scripts/
├── src/scientia/
│   ├── core/
│   ├── library/
│   ├── ingest/
│   ├── search/
│   ├── llm/
│   ├── chat/
│   ├── validation/
│   ├── taxonomy/
│   ├── projects/
│   ├── compute/
│   ├── ide/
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

### Interface cible

- Colonne gauche : prompt permanent, modèle, périmètre, file de tâches.
- Colonne centrale : conversation, réponses, citations cliquables, aperçu du passage.
- Colonne droite : arborescence documentaire, salle d'attente, domaines.

---

## Brique 1 — Socle technique

- [x] Configuration locale
- [x] Journalisation
- [x] Bus d'événements
- [x] Base SQLite
- [x] Permissions
- [x] Mode hors ligne strict
- [x] 12 tests passent
- [x] Brique 1 validée fonctionnellement
- [ ] Migrations versionnées
- [ ] Conversations et messages
- [ ] Sources et citations
- [ ] Statuts de validation
- [ ] Sauvegarde et export

| Jalon | Critère | Statut |
|---|---|---|
| J1 — Socle | Config, logs, événements, SQLite, permissions, hors ligne | [x] Validé — migrations et stockage avancé à prévoir |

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
- [x] Conserver l'historique

### 2.2 Arborescence et classification

- [x] Créer des domaines racine
- [x] Créer des sous-domaines
- [x] Créer des étiquettes libres
- [x] Assigner un document à plusieurs domaines
- [x] Renommer, fusionner ou supprimer un domaine
- [x] Proposer une classification automatique
- [x] Permettre la correction humaine
- [x] Conserver l'historique de classification

### 2.3 Interface de bibliothèque

- [x] Afficher l'arborescence
- [x] Rechercher un document
- [x] Filtrer par domaine, type, statut et date
- [~] Ouvrir un aperçu PDF
- [x] Afficher les métadonnées
- [x] Afficher le statut d'indexation
- [~] Permettre le drag-and-drop
- [x] Afficher les erreurs d'import

---

## Phases suivantes

- [~] Phase 3 — Salle d'attente
- [~] Phase 4 — Extraction et indexation
- [~] Phase 5 — Citations et export
- [~] Phase 6 — Sauvegardes
- [~] Phase 7 — Modèles IA locaux
- [~] Phase 8 — Chat scientifique
- [~] Phase 9 — Fiabilité scientifique
- [~] Phase 10 — Calculs et sciences
- [~] Phase 11 — Projets et notes
- [~] Phase 12 — IDE et exécution
- [~] Phase 13 — Recherche web contrôlée
- [~] Phase 14 — Plugins
- [~] Phase 15 — Qualité, portabilité et diffusion
- [~] Phase 16 — Interface locale
- [~] Phase 17 — Sécurité locale
- [~] Phase 18 — Sauvegarde et restauration

---

## Politique de tests

- Unitaires · intégration · end-to-end critiques
- RAG : retrieval, fidélité, refus, citations
- Scientifiques : maths, physique, chimie, biologie, électronique, astronomie
- Sécurité / confidentialité · performance · régression
- Aucune brique `VALIDÉ` si ses tests ne passent pas.

---


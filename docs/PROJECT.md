# Projet SCIENTIA

> Encyclopédie scientifique locale, open source, portable et auditable.

**Statut global :** `EN DÉVELOPPEMENT`  
**Environnement :** WSL Ubuntu 26.04  
**Langage principal :** Python  
**Tests :** pytest  
**Modèles locaux :** Ollama  
**Base locale :** SQLite  
**Dépendance cloud :** aucune obligatoire

---

## Principes non négociables

- [x] Le projet est 100 % open source.
- [x] L’application fonctionne localement.
- [x] Aucune donnée ne quitte la machine sans action explicite.
- [x] Toute réponse factuelle doit être liée à une source identifiable.
- [x] Une réponse sans source suffisante indique : « information non vérifiable ».
- [x] L’agent ne peut pas écrire directement dans la base de connaissances validée.
- [x] Toute fiche ou correction générée par l’IA est d’abord un brouillon.
- [x] Les calculs sont réalisés ou vérifiés par un moteur dédié.
- [x] Les domaines scientifiques sont ouverts et extensibles.
- [x] Chaque module est indépendant, testable et remplaçable.

---

## Environnement de développement

- [x] WSL Ubuntu 26.04
- [x] Python 3.14
- [x] Environnement virtuel `.venv`
- [x] `pip` à jour
- [x] `pyproject.toml`
- [x] pytest opérationnel
- [x] Git initialisé
- [x] Identité Git configurée
- [x] `.gitignore` configuré
- [x] Projet stocké dans le système de fichiers Linux de WSL

### Commandes de base

```bash
cd ~/PROJECTS/SCIENTIA
source .venv/bin/activate
pytest
```

---

## Règles de développement

- Une brique = un module, une API, des tests et une documentation.
- Chaque brique possède son propre dossier dans `src/scientia/`.
- Chaque brique possède ses tests dans `tests/`.
- Les tests doivent être relançables localement.
- Une brique n’est pas terminée sans tests verts.
- Une brique n’est pas validée sans validation humaine.
- Les données de test sont fictives et reproductibles.
- Les documents personnels ne sont jamais utilisés comme fixtures.
- Les modifications de l’IA sont des propositions, jamais des écritures directes dans la base validée.

### Definition of Done

Une brique est validée uniquement si :

- [ ] Ses tests unitaires passent.
- [ ] Ses tests d’intégration passent.
- [ ] Ses tests end-to-end critiques passent.
- [ ] Sa documentation est à jour.
- [ ] Elle fonctionne hors ligne lorsque requis.
- [ ] Elle ne casse pas les modules existants.
- [ ] Ses données sont exportables.
- [ ] Elle a été validée manuellement.
- [ ] Son statut est passé à `VALIDÉ`.

---

## Architecture

```text
SCIENTIA/
├── docs/
│   └── PROJECT.md
├── plugins/
├── scripts/
├── src/
│   └── scientia/
│       ├── core/
│       ├── library/
│       ├── ingest/
│       ├── search/
│       ├── llm/
│       ├── chat/
│       ├── validation/
│       ├── taxonomy/
│       ├── projects/
│       ├── compute/
│       ├── ide/
│       └── web/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── rag/
│   ├── scientific/
│   ├── e2e/
│   └── performance/
├── pyproject.toml
├── README.md
├── PROJECT.md
└── .gitignore
```

---

## Phase 0 — Cadrage

### 0.1 Définir le produit

- [x] Définir la vision du projet.
- [x] Définir les cas d’usage prioritaires.
- [x] Définir les limites du projet.
- [x] Choisir le nom : SCIENTIA.
- [x] Initialiser le dépôt Git.
- [ ] Choisir définitivement la licence : MIT ou Apache-2.0.
- [ ] Créer un dépôt distant GitHub, GitLab ou Codeberg.

**Statut :** [~] En cours

### 0.2 Définir le MVP

- [ ] Importer des PDF par glisser-déposer.
- [ ] Afficher une arborescence documentaire.
- [ ] Placer les documents dans une salle d’attente.
- [ ] Extraire le texte des PDF.
- [ ] Indexer les documents localement.
- [ ] Poser une question dans un prompt permanent.
- [ ] Obtenir une réponse avec citations de page et de passage.
- [ ] Refuser une réponse non sourcée.
- [ ] Fonctionner sans connexion Internet.

**Statut :** [ ] Non commencé

### 0.3 Définir les règles de fiabilité

- [ ] Définir les niveaux de source.
- [ ] Définir les statuts de connaissance.
- [ ] Définir la politique de citations obligatoires.
- [ ] Définir la gestion des contradictions.
- [ ] Définir la politique de calculs vérifiables.
- [ ] Définir les règles de confidentialité.

**Statut :** [ ] Non commencé

---

## Phase 1 — Socle technique

### 1.1 Initialiser le projet

- [x] Créer la structure de dépôt.
- [x] Créer `pyproject.toml`.
- [x] Créer l’environnement virtuel.
- [x] Installer pytest.
- [x] Configurer pytest.
- [x] Créer le premier test unitaire.
- [x] Vérifier que `pytest` passe.
- [x] Initialiser Git.
- [x] Configurer l’identité Git.
- [x] Créer `.gitignore`.
- [ ] Créer le premier commit.
- [ ] Ajouter ruff et mypy.
- [ ] Ajouter la CI GitHub Actions.

**Statut :** [~] En cours

### 1.2 Créer le noyau `core`

- [x] Créer le module `core`.
- [x] Créer la configuration locale.
- [x] Créer le premier test de configuration.
- [x] Créer la journalisation.
- [x] Créer les tests de journalisation.
- [x] Créer le bus d’événements.
- [x] Créer les tests du bus d’événements.
- [x] Créer la base SQLite.
- [x] Créer les migrations.
- [x] Créer les tests de base de données.
- [ ] Créer le système de permissions.
- [ ] Créer le mode hors ligne strict.

**Statut :** [~] En cours

### 1.3 Créer le stockage local

- [ ] Créer le schéma SQLite.
- [ ] Stocker les documents.
- [ ] Stocker les passages.
- [ ] Stocker les conversations.
- [ ] Stocker les sources et citations.
- [ ] Stocker les statuts de validation.
- [ ] Mettre en place les migrations.
- [ ] Mettre en place la sauvegarde et l’export.

**Statut :** [ ] Non commencé

---

## Brique 1 — Socle technique

| Élément | Statut | Tests requis | Commentaire |
|---|---|---|---|
| Structure du projet | [x] Validé | Structure vérifiée | `src/`, `tests/`, `docs/`, `plugins/`, `scripts/` |
| Environnement virtuel | [x] Validé | Installation vérifiée | Python 3.14, `.venv` |
| `pyproject.toml` | [x] Validé | Installation vérifiée | Projet installable avec `pip install -e ".[dev]"` |
| pytest | [x] Validé | `pytest` passe | `1 passed` |
| Git | [x] Validé | `git status` | Dépôt initialisé, identité configurée |
| `.gitignore` | [x] Validé | Fichiers générés exclus | `__pycache__`, `.venv`, `egg-info` |
| Configuration locale | [x] Validé | `test_config.py` | `default_config()` |
| Journalisation | [ ] À faire | `test_logging.py` | Fichier `scientia.log` |
| Bus d’événements | [ ] À faire | `test_events.py` | Publication et abonnement |
| Base SQLite | [ ] À faire | `test_database.py` | Schéma initial et migrations |
| Permissions | [ ] À faire | `test_permissions.py` | Refus par défaut |
| Mode hors ligne | [ ] À faire | `test_offline.py` | Aucun appel réseau |

### Critères de validation de la brique 1

- [ ] `pytest` passe avec tous les tests du noyau.
- [ ] La configuration est chargée depuis un fichier local.
- [ ] Les journaux sont écrits dans un fichier local.
- [ ] Les événements sont délivrés aux abonnés.
- [ ] La base SQLite est créée et migrée.
- [ ] Le mode hors ligne bloque les appels réseau non autorisés.
- [ ] La brique est validée manuellement.

**Statut :** [~] En cours

---

## Phase 2 — Bibliothèque documentaire

### 2.1 Gestion des documents

- [ ] Importer un fichier PDF.
- [ ] Importer plusieurs fichiers.
- [ ] Importer un dossier entier.
- [ ] Détecter le type de fichier.
- [ ] Calculer le hash du document.
- [ ] Détecter les doublons.
- [ ] Gérer les versions.
- [ ] Supprimer ou archiver un document.
- [ ] Conserver l’historique.

**Statut :** [ ] Non commencé

### 2.2 Arborescence et classification

- [ ] Créer des domaines racine.
- [ ] Créer des sous-domaines.
- [ ] Créer des étiquettes libres.
- [ ] Assigner un document à plusieurs domaines.
- [ ] Renommer, fusionner ou supprimer un domaine.
- [ ] Proposer une classification automatique.
- [ ] Permettre la correction humaine.
- [ ] Conserver l’historique de classification.

**Statut :** [ ] Non commencé

### 2.3 Interface de bibliothèque

- [ ] Afficher l’arborescence.
- [ ] Rechercher un document.
- [ ] Filtrer par domaine, type, statut et date.
- [ ] Ouvrir un aperçu PDF.
- [ ] Afficher les métadonnées.
- [ ] Afficher le statut d’indexation.
- [ ] Permettre le drag-and-drop.
- [ ] Afficher les erreurs d’import.

**Statut :** [ ] Non commencé

---

## Phase 3 — Salle d’attente

### 3.1 File d’attente d’import

- [ ] Créer une zone de dépôt par drag-and-drop.
- [ ] Afficher les fichiers en attente.
- [ ] Afficher la progression.
- [ ] Détecter les erreurs.
- [ ] Relancer un traitement.
- [ ] Annuler un traitement.
- [ ] Prioriser les fichiers.
- [ ] Conserver l’historique.

**Statut :** [ ] Non commencé

### 3.2 Analyse automatique

- [ ] Détecter le type de document.
- [ ] Extraire le titre.
- [ ] Extraire les auteurs.
- [ ] Extraire la date.
- [ ] Extraire le DOI, ISBN ou identifiant.
- [ ] Détecter la langue.
- [ ] Proposer un domaine.
- [ ] Proposer des mots-clés.
- [ ] Signaler les doublons.

**Statut :** [ ] Non commencé

### 3.3 Validation humaine

- [ ] Afficher la proposition de classification.
- [ ] Accepter la proposition.
- [ ] Modifier la proposition.
- [ ] Rejeter le document.
- [ ] Créer un nouveau domaine.
- [ ] Enregistrer la décision.
- [ ] Empêcher l’intégration non validée.

**Statut :** [ ] Non commencé

---

## Phase 4 — Extraction et indexation

### 4.1 Extraction PDF

- [ ] Extraire le texte.
- [ ] Conserver le numéro de page.
- [ ] Détecter les titres et sections.
- [ ] Extraire les métadonnées.
- [ ] Extraire les tableaux.
- [ ] Extraire les figures et légendes.
- [ ] Extraire les équations.
- [ ] Gérer les PDF scannés par OCR.
- [ ] Signaler les pages illisibles.

**Statut :** [ ] Non commencé

### 4.2 Découpage en passages

- [ ] Découper par sections.
- [ ] Découper par paragraphes.
- [ ] Ajouter un chevauchement.
- [ ] Conserver la page et la section.
- [ ] Éviter de couper une formule ou un tableau.
- [ ] Détecter les références bibliographiques.
- [ ] Associer chaque passage à son document.

**Statut :** [ ] Non commencé

### 4.3 Index de recherche

- [ ] Mettre en place la recherche lexicale.
- [ ] Mettre en place la recherche vectorielle.
- [ ] Combiner les deux approches.
- [ ] Filtrer par domaine.
- [ ] Filtrer par statut.
- [ ] Filtrer par type de document.
- [ ] Retourner les passages pertinents.
- [ ] Retourner les citations précises.
- [ ] Mesurer la qualité de la recherche.

**Statut :** [ ] Non commencé

---

## Phase 5 — Modèles IA locaux

### 5.1 Intégration des modèles

- [ ] Intégrer Ollama.
- [ ] Télécharger et gérer les modèles.
- [ ] Détecter les modèles disponibles.
- [ ] Sélectionner un modèle.
- [ ] Gérer le streaming.
- [ ] Gérer les erreurs.
- [ ] Changer de modèle sans redémarrer.
- [ ] Mesurer la consommation.

**Statut :** [ ] Non commencé

### 5.2 Intégration des embeddings

- [ ] Intégrer un modèle d’embeddings local.
- [ ] Générer les vecteurs.
- [ ] Stocker les vecteurs.
- [ ] Mettre à jour l’index.
- [ ] Changer de modèle d’embeddings.
- [ ] Reconstruire l’index.

**Statut :** [ ] Non commencé

### 5.3 Prompts et garde-fous

- [ ] Créer un prompt système strict.
- [ ] Interdire les réponses sans citation.
- [ ] Distinguer fait, déduction, hypothèse et inconnu.
- [ ] Ajouter un mode « sources uniquement ».
- [ ] Ajouter un mode « explication pédagogique ».
- [ ] Ajouter un mode « vérification critique ».
- [ ] Ajouter « montrer les sources ».
- [ ] Ajouter « vérifier cette affirmation ».

**Statut :** [ ] Non commencé

---

## Phase 6 — Chat scientifique

### 6.1 Interface de conversation

- [ ] Créer le prompt permanent à gauche.
- [ ] Créer la zone de conversation au centre.
- [ ] Créer la bibliothèque à droite.
- [ ] Afficher l’historique.
- [ ] Créer plusieurs conversations.
- [ ] Renommer une conversation.
- [ ] Supprimer une conversation.
- [ ] Exporter une conversation.

**Statut :** [ ] Non commencé

### 6.2 Réponses sourcées

- [ ] Afficher les citations.
- [ ] Rendre les citations cliquables.
- [ ] Ouvrir le passage source.
- [ ] Surligner le passage.
- [ ] Afficher document, page et section.
- [ ] Afficher le niveau de fiabilité.
- [ ] Afficher les sources non retenues.
- [ ] Copier une citation.

**Statut :** [ ] Non commencé

### 6.3 Sélection et question

- [ ] Sélectionner un passage.
- [ ] Demander une explication.
- [ ] Demander une reformulation.
- [ ] Demander une traduction.
- [ ] Demander une vérification.
- [ ] Demander une conversion en équation.
- [ ] Comparer avec une autre source.
- [ ] Créer une note.

**Statut :** [ ] Non commencé

---

## Phase 7 — Fiabilité scientifique

### 7.1 Base de connaissances validée

- [ ] Créer les fiches de connaissances.
- [ ] Distinguer documents et fiches.
- [ ] Créer les statuts de validation.
- [ ] Créer une fiche par l’agent.
- [ ] Forcer la relecture humaine.
- [ ] Modifier humainement.
- [ ] Conserver l’historique.
- [ ] Rejeter avec motif.

**Statut :** [ ] Non commencé

### 7.2 Traçabilité

- [ ] Journaliser les questions.
- [ ] Journaliser les documents récupérés.
- [ ] Journaliser les sources utilisées.
- [ ] Journaliser les réponses.
- [ ] Journaliser les modifications.
- [ ] Journaliser les décisions humaines.
- [ ] Exporter le journal.
- [ ] Auditer une réponse.

**Statut :** [ ] Non commencé

### 7.3 Détection de contradictions

- [ ] Comparer les sources.
- [ ] Signaler les désaccords.
- [ ] Afficher les conditions de validité.
- [ ] Proposer une source plus fiable.
- [ ] Créer une tâche de vérification.
- [ ] Marquer une information contestée.

**Statut :** [ ] Non commencé

---

## Phase 8 — Calculs et sciences

### 8.1 Moteur de calcul

- [ ] Intégrer SymPy.
- [ ] Intégrer NumPy.
- [ ] Intégrer SciPy.
- [ ] Vérifier les équations.
- [ ] Résoudre des équations.
- [ ] Calculer dérivées et intégrales.
- [ ] Vérifier les unités.
- [ ] Vérifier les ordres de grandeur.
- [ ] Afficher les étapes.

**Statut :** [ ] Non commencé

### 8.2 Fiches scientifiques

- [ ] Fiche concept.
- [ ] Fiche formule.
- [ ] Fiche constante.
- [ ] Fiche composant.
- [ ] Fiche molécule.
- [ ] Fiche procédure.
- [ ] Fiche maladie.
- [ ] Fiche mission spatiale.
- [ ] Fiche méthode expérimentale.

**Statut :** [ ] Non commencé

### 8.3 Domaines ouverts

- [ ] Activer les domaines de départ.
- [ ] Créer des domaines personnalisés.
- [ ] Ajouter médecine.
- [ ] Ajouter astronomie.
- [ ] Ajouter informatique.
- [ ] Ajouter géologie.
- [ ] Ajouter environnement.
- [ ] Ajouter ingénierie.
- [ ] Importer des ontologies externes.

**Statut :** [ ] Non commencé

---

## Phase 9 — Projets et notes

### 9.1 Espace projet

- [ ] Créer un projet.
- [ ] Nommer et décrire un projet.
- [ ] Associer des documents.
- [ ] Créer des notes.
- [ ] Créer des tâches.
- [ ] Créer des objectifs.
- [ ] Créer des hypothèses.
- [ ] Créer des décisions.
- [ ] Exporter un projet.

**Statut :** [ ] Non commencé

### 9.2 Notes liées

- [ ] Créer des notes Markdown.
- [ ] Supporter LaTeX.
- [ ] Créer des liens entre notes.
- [ ] Lier une note à un PDF.
- [ ] Lier une note à une page.
- [ ] Lier une note à une formule.
- [ ] Lier une note à un calcul.
- [ ] Générer un graphe de connaissances.

**Statut :** [ ] Non commencé

### 9.3 Bibliographie

- [ ] Importer par DOI.
- [ ] Importer par ISBN.
- [ ] Importer depuis arXiv.
- [ ] Importer depuis PubMed.
- [ ] Générer du BibTeX.
- [ ] Générer du CSL-JSON.
- [ ] Générer une bibliographie.
- [ ] Détecter les références manquantes.

**Statut :** [ ] Non commencé

---

## Phase 10 — IDE et exécution

### 10.1 Éditeur de code

- [ ] Éditeur léger.
- [ ] Python.
- [ ] C/C++.
- [ ] Julia.
- [ ] R.
- [ ] MATLAB/Octave.
- [ ] LaTeX.
- [ ] Markdown.
- [ ] Verilog/VHDL.

**Statut :** [ ] Non commencé

### 10.2 Exécution locale

- [ ] Exécuter Python.
- [ ] Exécuter C/C++.
- [ ] Exécuter Julia.
- [ ] Exécuter R.
- [ ] Afficher la sortie.
- [ ] Afficher les erreurs.
- [ ] Afficher les graphiques.
- [ ] Afficher les tableaux.
- [ ] Conserver les résultats.

**Statut :** [ ] Non commencé

### 10.3 Lien code-science

- [ ] Générer du code.
- [ ] Expliquer les hypothèses.
- [ ] Vérifier les unités.
- [ ] Lier le code à une source.
- [ ] Lier un résultat à une note.
- [ ] Rejouer un calcul.
- [ ] Comparer plusieurs modèles.
- [ ] Exporter un notebook.

**Statut :** [ ] Non commencé

---

## Phase 11 — Recherche web contrôlée

### 11.1 Sources fiables

- [ ] arXiv.
- [ ] PubMed.
- [ ] OpenAlex.
- [ ] Crossref.
- [ ] HAL.
- [ ] NIST.
- [ ] BIPM.
- [ ] Sources constructeurs.
- [ ] Liste blanche configurable.

**Statut :** [ ] Non commencé

### 11.2 Collecte de documents

- [ ] Rechercher un sujet.
- [ ] Filtrer les résultats.
- [ ] Télécharger les PDF accessibles.
- [ ] Extraire les métadonnées.
- [ ] Détecter les doublons.
- [ ] Envoyer en salle d’attente.
- [ ] Enregistrer URL et date.
- [ ] Enregistrer la licence.

**Statut :** [ ] Non commencé

### 11.3 Veille scientifique

- [ ] Alertes par sujet.
- [ ] Suivi des articles.
- [ ] Suivi des normes.
- [ ] Suivi des mises à jour.
- [ ] Revue hebdomadaire.
- [ ] Classement des nouveautés.
- [ ] Rejet d’une source.

**Statut :** [ ] Non commencé

---

## Phase 12 — Plugins et extensibilité

### 12.1 Système de plugins

- [ ] Manifeste.
- [ ] Permissions.
- [ ] Points d’extension.
- [ ] Installation locale.
- [ ] Désactivation.
- [ ] Mise à jour.
- [ ] Isolation.
- [ ] Journalisation.

**Statut :** [ ] Non commencé

### 12.2 Plugins prioritaires

- [ ] arXiv.
- [ ] PubMed.
- [ ] OpenAlex.
- [ ] Zotero.
- [ ] Obsidian.
- [ ] LaTeX.
- [ ] BibTeX.
- [ ] SymPy.
- [ ] Unités.
- [ ] Exercices.

**Statut :** [ ] Non commencé

---

## Phase 13 — Qualité, portabilité et diffusion

### 13.1 Qualité

- [ ] Tests unitaires.
- [ ] Tests d’intégration.
- [ ] Tests de recherche.
- [ ] Tests de citation.
- [ ] Tests de non-hallucination.
- [ ] Tests de performance.
- [ ] Tests multi-systèmes.
- [ ] Documentation développeur.
- [ ] Documentation utilisateur.

**Statut :** [ ] Non commencé

### 13.2 Portabilité

- [ ] Dossier portable.
- [ ] Linux.
- [ ] Windows.
- [ ] macOS.
- [ ] Export bibliothèque.
- [ ] Import bibliothèque.
- [ ] Export projet.
- [ ] Import projet.
- [ ] Hors ligne.

**Statut :** [ ] Non commencé

### 13.3 Diffusion open source

- [ ] README.
- [ ] Installation.
- [ ] Contribution.
- [ ] Sécurité.
- [ ] Confidentialité.
- [ ] Releases.
- [ ] Issues.
- [ ] Modèles compatibles.

**Statut :** [ ] Non commencé

---

## Jalons de validation

| Jalon | Critère | Statut |
|---|---|---|
| J1 — Socle | Configuration, logs, événements et SQLite fonctionnels | [~] En cours |
| J2 — Bibliothèque | Un PDF peut être importé, classé et retrouvé | [ ] Non validé |
| J3 — Salle d’attente | Un PDF est analysé et attend validation | [ ] Non validé |
| J4 — Indexation | Une question retrouve les bons passages | [ ] Non validé |
| J5 — Chat sourcé | Une réponse affiche des citations cliquables | [ ] Non validé |
| J6 — Hors ligne | Tout fonctionne sans Internet | [ ] Non validé |
| J7 — Validation | Une fiche IA ne devient jamais valide sans relecture | [ ] Non validé |
| J8 — Calculs | Un calcul est exécutable, vérifiable et traçable | [ ] Non validé |
| J9 — Projets | Un projet relie documents, notes, calculs et sources | [ ] Non validé |
| J10 — IDE | Du code peut être écrit, exécuté et relié à une source | [ ] Non validé |
| J11 — Web | Une source fiable peut être trouvée, importée et indexée | [ ] Non validé |
| J12 — Plugins | Un plugin ajoute une capacité sans modifier le noyau | [ ] Non validé |
| J13 — Portable | L’application peut être exportée, déplacée et relancée | [ ] Non validé |

---

## Prochaine action

1. Créer le premier commit Git.
2. Créer `src/scientia/core/logging.py`.
3. Créer `tests/unit/test_logging.py`.
4. Lancer `pytest`.
5. Créer `src/scientia/core/events.py`.
6. Créer `tests/unit/test_events.py`.
7. Lancer `pytest`.
8. Créer `src/scientia/core/database.py`.
9. Créer `tests/unit/test_database.py`.
10. Valider la brique 1.

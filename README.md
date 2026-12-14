# SCIENTIA

L'atelier scientifique local et open source où l'on documente, code et gère ses projets sur des bases sourcées, sans jamais laisser l'IA inventer.

SCIENTIA est un poste de travail scientifique local, 100 % open source et utilisable hors ligne. Il réunit une encyclopédie bâtie sur vos propres documents, une gestion de projets et un IDE multi-langage qui s'adapte au langage utilisé. Chaque projet repose sur une documentation solide : les réponses sont citées et vérifiables, les calculs sont contrôlés par un moteur dédié, et l'outil refuse de répondre sans preuves.

> L'IA propose, l'humain valide. Aucune écriture automatique dans la base validée.

## Les trois piliers

- **Savoir** : une encyclopédie personnelle alimentée par vos PDF, avec citations et refus de répondre sans preuve.
- **Projet** : des espaces de projet avec notes, suivi et graphe de connaissances, ancrés dans la documentation.
- **Création** : un IDE qui s'adapte au langage et des calculs vérifiables, pour lancer des projets sans approximation.

## État du projet

Version 0.1.0, en développement. La base actuelle fournit une interface en ligne de commande (conversations, domaines) et un mode hors ligne : les connexions réseau sont bloquées dès le démarrage de la commande `scientia`. Le reste est décrit dans la feuille de route : [docs/PROJECT.md](docs/PROJECT.md).

## Installation

Python 3.11 ou plus récent est requis.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
scientia --version
scientia --help
```

## Développement

```bash
ruff check .
mypy src
pytest -q
```

Le fichier [docs/PROJECT.md](docs/PROJECT.md) est la source de vérité du projet.

## Licence

SCIENTIA est distribué sous licence GNU AGPL-3.0-only : voir le fichier [LICENSE](LICENSE).

Copyright © 2026 Geoffroy Saunier.

# Contribuer à SCIENTIA

## Licence

SCIENTIA est distribué sous licence AGPL-3.0-only. Toute contribution acceptée est publiée sous cette même licence. Vous conservez le copyright sur votre contribution : il n'y a ni cession de droits ni accord de licence à signer.

## Certificat d'origine (DCO)

Chaque commit doit porter une ligne `Signed-off-by`. Elle certifie que vous avez écrit la contribution, ou que vous avez le droit de la soumettre sous la licence du projet, selon le texte du [Developer Certificate of Origin 1.1](https://developercertificate.org).

Ajoutez la ligne automatiquement avec l'option `-s` :

```bash
git commit -s -m "type: description"
```

Le nom et l'adresse utilisés viennent de `user.name` et `user.email` dans votre configuration git. Les contributions anonymes ne sont pas acceptées. Pour un commit déjà fait : `git commit --amend -s`.

## Avant de proposer une modification

```bash
ruff check .
mypy src
pytest -q
```

Les trois commandes doivent passer sans erreur. Le fichier `docs/PROJECT.md` reste la source de vérité du projet.

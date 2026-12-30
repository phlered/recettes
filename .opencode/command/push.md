---
description: Publie les nouvelles recettes du projet recettes en ligne : ajoute _recettes/, images/ et _data/themes.yml à Git, crée un commit automatique et pousse sur la branche main (déclenche le déploiement GitHub Pages)
---

Tu publies les modifications de recettes de ce projet sur le site en ligne (GitHub Pages).

## Arguments reçus

`$ARGUMENTS`

- **Vide** → le script construit le message de commit automatiquement.
- **Texte fourni** → utilisé tel quel comme message de commit.

## Marche à suivre (rapide : une seule commande)

Exécute **une seule** commande Bash, sans autre commande d'inspection préalable :

```bash
bash .opencode/skills/recette-depuis-pdf/scripts/push-recettes.sh "$ARGUMENTS"
```

Ce script (déjà autorisé) fait tout :
- vérifie qu'on est bien sur `main` ;
- ajoute uniquement `_recettes/`, `images/` et `_data/themes.yml` ;
- construit le message de commit si nécessaire (nouveaux titres, ou `modif recette` / `modif image`) ;
- s'il n'y a rien à publier, l'indique et s'arrête ;
- crée le commit, pousse sur `origin main` sans jamais forcer, et affiche le hash court et les fichiers laissés de côté.

Réponds ensuite en une ou deux lignes avec le résultat affiché par le script :
- succès : `Publié sur le site : <message du commit> (<hash court>). GitHub Pages se met à jour dans 1 à 2 minutes.`
- ajoute une courte phrase si des fichiers ont été laissés de côté ;
- échec : rapporte l'erreur telle quelle et conseille sans rien forcer.

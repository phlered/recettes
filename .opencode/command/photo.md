---
description: Ajoute une photo à une fiche de recette existante — /photo <slug> <chemin-image>
---

Tu ajoutes une photo à une fiche de recette du projet **recettes**, sans faire de commit ni de push (c'est le rôle de `/push`).

## Arguments reçus

`$ARGUMENTS`

Le premier mot est le **slug** de la recette (nom du fichier sans `.md`) ; le reste, s'il est fourni, est le **chemin de l'image** (entre guillemets si nécessaire).

## Règles

- **Commandes shell** : une seule commande simple par appel Bash, sans chaînage (`;`, `&&`, `||`), sans pipe (`|`) ni substitution de commande.
- Si le slug est vide → pose **une seule question fermée** pour le demander.
- Vérifie que `_recettes/<slug>.md` existe ; sinon signale-le et arrête-toi.
- Si le chemin de l'image n'est pas fourni : demande-le à l'utilisateur (une seule question), ou essaie de retrouver le fichier avec `mdfind -name "<nom.jpg>"` puis fais confirmer.
- Le script refuse d'écraser une image existante : si c'est le cas, préviens et demande.

## Étapes

1. Vérifier la fiche `_recettes/<slug>.md` (`ls`).
2. Lancer le script (déjà autorisé) :
   ```bash
   bash .opencode/skills/recette-depuis-pdf/scripts/photo-recette.sh "<slug>" "<chemin-image>"
   ```
   Il copie l'image dans `images/<slug>.<ext>`, archive l'original dans `pdfs/<slug>.<ext>` (non publié), et ajoute/active la ligne image dans la fiche.
3. Thèmes : si la fiche est encore vierge (sections vides), **ne pas** modifier `_data/themes.yml`. Si elle est remplie et sans ligne de thème, l'ajouter à sa place alphabétique selon les règles de `/recette`.
4. Vérifier : la ligne image dans la fiche pointe vers `images/<slug>.<ext>`, l'image existe, et `git status --short` ne montre pas `pdfs/`.

## Réponse finale

Réponds très court :

`Photo ajoutée à <slug> : images/<slug>.<ext> (original local non publié : pdfs/<slug>.<ext>). /push permet de publier.`

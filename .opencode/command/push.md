---
description: Publie les nouvelles recettes du projet recettes en ligne : ajoute _recettes/ et images/ à Git, crée un commit automatique et pousse sur la branche main (déclenche le déploiement GitHub Pages)
---

Tu publies les modifications de recettes de ce projet sur le site en ligne (GitHub Pages).

## Arguments reçus

`$ARGUMENTS`

- **Vide** → message de commit automatique (voir plus bas).
- **Texte fourni** → utilise ce texte comme message de commit personnalisé (ex. `/push recette tarte citron`).

## Étapes obligatoires

1. **Inspecte l'état Git** :
   - `git status --short`
   - `git diff --stat` et `git log --oneline -3`
   - Vérifie la branche courante (`git branch --show-current`). Le site est déployé depuis **`main`** : si la branche n'est pas `main`, signale-le et pose une seule question fermée avant de continuer (ne fais pas de changement de branche de ta propre initiative).
2. **S'il n'y a aucune modification** (ni fichier modifié ni nouveau fichier) : réponds simplement `Rien à publier : aucune modification.` et arrête-toi.
3. **Sélectionne les fichiers à publier** :
   - Ajoute uniquement les recettes et leurs images : `git add _recettes images`.
   - Vérifie ensuite avec `git status --short` ce qui est indexé.
   - Ne commite **jamais** de secrets, fichiers de configuration locaux, `.DS_Store`, `_site/`, `vendor/` ni fichiers hors recettes/images. Si d'autres fichiers modifiés existent, laisse-les de côté et signale-le brièvement dans la réponse finale.
4. **Choisis le message de commit** :
   - Si l'argument `$ARGUMENTS` est non vide et raisonnable : l'utiliser tel quel (sans guillemets).
   - Sinon : construis un message court dans le style du dépôt (ex. `recette samosas`, `recette verrine betterave`), à partir des nouvelles fiches ajoutées :
     - repère les fichiers `.md` nouvellement ajoutés dans `_recettes/` (`git diff --cached --name-only --diff-filter=A -- _recettes`), prends leur titre depuis le front matter (`title:`) ou à défaut le nom de fichier sans `.md` ;
     - un seul fichier → `recette <titre court en minuscules>` ;
     - plusieurs fichiers → `recette <titre1>, <titre2>` (ou `recettes ...`).
   - S'il n'y a que des modifications d'images/fichiers existants : `modif image` ou `modif recette`.
5. **Crée le commit** : `git commit -m "<message>"`.
   - Si le commit échoue (hook, identité git manquante…), affiche l'erreur, ne force rien et explique brièvement.
6. **Pousse sur GitHub** : `git push origin main`.
   - N'utilise jamais `--force`. Si le push est refusé (branche en retard), affiche l'erreur et stop sans réécrire l'historique.
7. **Vérifie** l'issue du push (le dernier commit envoyé) et réponds.

## Réponse finale

Réponds en une ou deux lignes :

- en cas de succès : `Publié sur le site : <message du commit> (<hash court>). GitHub Pages se met à jour dans 1 à 2 minutes.`
- s'il y avait des fichiers non publiés laissés de côté : ajoute une courte phrase les mentionnant.
- en cas d'échec : explique la cause et l'action conseillée.

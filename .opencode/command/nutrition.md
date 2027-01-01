---
description: Calcule ou met à jour les valeurs nutritionnelles par portion des recettes avec Ciqual 2025 (/nutrition [slug...])
---

Tu mets à jour les valeurs nutritionnelles des fiches du projet **recettes** avec le script déterministe Ciqual.

## Arguments reçus

`$ARGUMENTS`

- **Vide ou `toutes`** → toutes les fiches : `python3 .opencode/skills/nutrition/scripts/nutrition.py --toutes`
- **`manquantes`** → uniquement les fiches sans bloc `nutrition:` : `python3 .opencode/skills/nutrition/scripts/nutrition.py --manquantes`
- **Un ou plusieurs slugs** → ces fiches uniquement.

## Marche à suivre

1. Lis le skill `.opencode/skills/nutrition/SKILL.md`.
2. Lance d'abord un `--dry-run` sur le périmètre demandé.
3. Analyse les alertes :
   - ingrédient non reconnu : cherche son code exact dans `.opencode/skills/nutrition/data/ciqual.json` ; si tu es sûr, ajoute l'alias dans `data/alias.yml` et relance le dry-run ;
   - ingrédient sans quantité ou recette vague : ne l'invente pas, signale-le ;
   - valeur aberrante : vérifie l'ingrédient ou l'unité avant d'écrire.
4. Écris les blocs `nutrition:` avec le script (sans `--dry-run`).
5. Vérifie que le YAML reste valide et résume : nombre de fiches, valeurs notables, alertes restantes.

Ne commite ni ne pousse : la publication passe par `/push`.

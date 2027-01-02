---
name: nutrition
description: Calcule et met à jour les valeurs nutritionnelles par portion des fiches du projet recettes avec la table Ciqual 2025. Utiliser quand l'utilisateur demande les calories/macronutriments d'une recette, veut ajouter ou corriger le bloc `nutrition:` d'une fiche, ou après création/import d'une recette.
---

# Nutrition des recettes (Ciqual 2025)

Le script `scripts/nutrition.py` lit les ingrédients d'une fiche (YAML `ingredients` ou section Markdown), les convertit en grammes, cherche l'aliment dans `data/ciqual.json`, puis écrit un bloc `nutrition:` dans le front matter YAML.

## Commandes

- Vérifier sans écrire :
  `python3 .opencode/skills/nutrition/scripts/nutrition.py --dry-run <slug>`
- Écrire pour une ou plusieurs fiches :
  `python3 .opencode/skills/nutrition/scripts/nutrition.py <slug> [<slug> ...]`
- Écrire toutes les fiches :
  `python3 .opencode/skills/nutrition/scripts/nutrition.py --toutes`
- Écrire uniquement celles qui n'ont pas encore de bloc `nutrition:` :
  `python3 .opencode/skills/nutrition/scripts/nutrition.py --manquantes`

Le script affiche par fiche les kcal/portion, les apports principaux et les alertes.

## Données calculées

- Stockées dans `nutrition:` du front matter de `_recettes/<slug>.md`.
- Toujours **par portion** : total des ingrédients ÷ `servings`.
- 13 indicateurs : `kcal`, `proteins_g`, `carbohydrates_g`, `sugars_g`, `fiber_g`, `fat_g`, `saturated_fat_g`, `monounsaturated_fat_g`, `polyunsaturated_fat_g`, `cholesterol_mg`, `sodium_mg`, `salt_g`, `potassium_mg`.
- Champs complémentaires (v2) :
  - `portion_g`, `portion_g_estime` : poids cru total ÷ portions ;
  - `added_sugars_g`, `added_sugars_estime` : sucres ajoutés estimés à partir des ingrédients sucrants ;
  - `groupes` : poids des ingrédients classés par `data/groupes.yml` (légumes, fruits, légumineuses, céréales complètes, fruits à coque, poissons gras, viandes transformées, huiles végétales, sucres ajoutés) ;
  - `reperes`: trois notes continues 0–100 `coeur`, `glycemie`, `poids_satiete`, sans note globale ;
  - `reperes_estimes` et `reperes_detail` : badge d'estimation et valeurs ayant servi aux repères.
- La méthode, les seuils et les sources sont documentés dans `reperes-nutritionnels.md` à la racine du site (page `/reperes-nutritionnels/`).
- `source: "Ciqual 2025 (ANSES)"`, `base: "portion"`.
- `servings_estimated: true` quand la fiche ne donne pas de nombre de portions (hypothèse : 8 pour pâtisseries/pains, sinon 4).
- `confidence`, `missing_ingredients`, `uncertain_ingredients` signalent les ingrédients sans quantité ou non reconnus. Ne pas masquer ces alertes.
- Les trois repères ne sont pas un avis médical ni un Nutri-Score officiel ; ne pas modifier les seuils sans mettre à jour `reperes-nutritionnels.md`.

## Règles

- Ne jamais inventer de quantité ni de code Ciqual. La valeur nutritionnelle vient uniquement du script.
- Les valeurs sont **par portion**, jamais pour toute la tablée ni multipliées par les convives.
- `servings` dans le front matter est prioritaire ; sinon le script cherche « pour N personnes », sinon estime.
- Pour ajouter un aliment fréquent : vérifier son code dans `data/ciqual.json`, ajouter la correspondance dans `data/alias.yml` (clés en minuscules, sans accents ; la clé la plus longue est testée d'abord), puis relancer `--dry-run`.
- Pour améliorer le classement d'un ingrédient dans les groupes protecteurs ou les sucres ajoutés, compléter `data/groupes.yml` (codes Ciqual, expressions `mots`, exclusions `exclure`) puis relancer `--dry-run`.
- `__IGNORE__` dans `alias.yml` écarte un ingrédient non pertinent (ex. charbon actif) sans le compter.
- Après modification, vérifier les alertes et les valeurs aberrantes (kcal/portion). Une recette avec des quantités vagues reste en `confidence: faible` : le signaler à l'utilisateur.
- Ne pas committer ni pousser sans demande explicite (`/push`).

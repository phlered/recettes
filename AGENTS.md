# Mode d'emploi — agent `cuisinier` (projet recettes)

Site Jekyll de recettes publié sur GitHub Pages. L'agent par défaut de ce dossier est **`cuisinier`**.

## Commandes disponibles (à taper dans opencode, en commençant par `/`)

| Commande | Effet |
| --- | --- |
| `/recette https://…` | Importe une recette depuis une page web (titre, quantités, étapes, image, source). |
| `/recette fichier.pdf` | Importe une recette depuis un PDF ou un scan (conversion locale, recadrage de l'image, PDF archivé en local seulement). |
| `/recette photo.jpg` | Importe une recette depuis une photo (recette ou page de magazine). |
| `/recette Titre de la recette` | Crée une fiche vierge à remplir à la main. |
| `/photo <slug> <chemin-image>` | Ajoute une photo à une fiche existante, ex. `/photo ceviche_de_legumes ~/Downloads/photo.jpg`. |
| `/push` ou `/push message` | Publie sur le site (`_recettes/`, `images/` et `_data/themes.yml`) : commit + push sur `main`. |
| `/nutrition [slug...]` | Calcule/met à jour les valeurs nutritionnelles par portion avec Ciqual (`toutes`, `manquantes` ou slugs). |
| `/aide` | Affiche ce mode d'emploi dans la conversation. |

Astuce : tape `/` dans opencode pour voir la liste des commandes.

## Créer une recette : que se passe-t-il ?

1. La fiche est créée dans `_recettes/<slug>.md` (slug en minuscules avec `_`).
2. L'image est enregistrée dans `images/<slug>.<ext>` et référencée dans la fiche.
3. Les thèmes sont ajoutés dans `_data/themes.yml` (`entree`, `plat`, `dessert`, `vegetarien`, `saison`…).
4. La source PDF/photo est archivée uniquement dans `pdfs/` (ignoré par Git, jamais publié).
5. Rien n'est commité : c'est `/push` qui publie.

## Exemples

- `/recette https://www.marmiton.org/recettes/recette_…`
- `/recette veloute_potimarron_lard.pdf`
- `/photo ceviche_de_legumes ~/Downloads/ceviche_legume.jpg`
- `/push recettes : tarte aux pommes, velouté de potimarron`

## Règles du projet

- Ne pas inventer d'ingrédient, de quantité ou d'étape.
- Une seule commande shell simple par appel Bash (pas de `;`, `&&`, `|`), pour éviter les demandes d'autorisation.
- Ne pas écraser une fiche ou une image existante.
- Ne pas publier les PDF/photos sources ni de secrets ; `/push` n'ajoute que `_recettes/`, `images/` et `_data/themes.yml`.
- Nutrition : valeurs **par portion** uniquement, calculées par `.opencode/skills/nutrition/scripts/nutrition.py` avec Ciqual 2025 ; ne jamais inventer de quantité ni de code ; conserver `confidence`, `missing_ingredients`, `uncertain_ingredients`, les estimations et les trois repères (`coeur`, `glycemie`, `poids_satiete`). La méthode et les sources sont dans `reperes-nutritionnels.md`.
- Après modification de la configuration ou des commandes : quitter et relancer opencode.

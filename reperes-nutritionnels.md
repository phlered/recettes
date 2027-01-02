---
layout: default
title: Repères nutritionnels des recettes
permalink: /reperes-nutritionnels/
description: Méthode de calcul des valeurs par portion et des trois repères Cœur, Équilibre glycémique et Poids-satiété.
---

# Repères nutritionnels des recettes

Chaque fiche du site peut afficher un bouton **« ≈ kcal / portion »** qui ouvre une analyse complète : les 13 valeurs nutritionnelles par portion, le poids estimé de la portion et **trois repères** :

- **Cœur** : acides gras saturés, sel, fibres et place des végétaux protecteurs ;
- **Équilibre glycémique** : sucres ajoutés estimés, fibres et qualité des glucides ;
- **Poids-satiété** : densité énergétique, protéines + fibres et taille de la portion.

Il n'y a **pas de note globale** : un aliment peut être favorable sur un axe et défavorable sur un autre. Les repères sont des **indicateurs indicatifs**, pas un diagnostic médical ni un avis individuel. Une alimentation équilibrée se juge sur l'ensemble de la journée et de la semaine, pas sur une recette isolée.

## 1. Calcul des valeurs par portion

1. Chaque ingrédient est rapproché de la table **Ciqual 2025** de l'ANSES (via `data/alias.yml` et, à défaut, une correspondance automatique).
2. Les quantités sont converties en grammes. Les liquides sont assimilés à 1 g/mL. Les unités domestiques utilisent des poids moyens (cuillère à soupe 15 g, cuillère à café 5 g, etc.).
3. Les 13 valeurs sont additionnées pour la recette, puis divisées par le nombre de portions.
4. Les aliments non reconnus, les quantités absentes et les recettes sans nombre de portions explicite sont signalés. Une valeur signalée **estimation** n'est pas une valeur de laboratoire.

Le calcul est **par portion** : il ne multiplie jamais par le nombre de convives et n'affiche pas de total « tablée ».

### Champs calculés supplémentaires

- `portion_g` : poids cru total des ingrédients divisé par le nombre de portions. C'est une approximation avant cuisson : les soupes, réductions et plats mijotés perdent de l'eau à la cuisson.
- `added_sugars_g` / sucres ajoutés estimés : somme des sucres Ciqual des ingrédients classés comme sucrants ajoutés (sucre, miel, sirop, confiture, chocolat, biscuits, etc.). Les sucres naturels du lait ou des fruits entiers ne sont pas comptés comme ajoutés, mais l'estimation reste imparfaite.
- `groupes` : poids des ingrédients classés en légumes, fruits, légumineuses, céréales complètes, fruits à coque, poissons gras, viandes transformées, huiles végétales et sucres ajoutés (classification dans `data/groupes.yml`).

## 2. Calcul des trois repères

Chaque repère est une note continue de **0 à 100**, obtenue par moyenne pondérée de sous-scores. Les sous-scores sont interpolés linéairement entre les points d'ancrage ci-dessous (les valeurs extrêmes sont plafonnées à 0 ou 100). Les seuils sont des **repères internes** inspirés des références de santé publique ; ils ne constituent pas une norme officielle.

### Cœur

| Composante | Poids | Points d'ancrage |
|---|---:|---|
| Acides gras saturés en % de l'énergie | 35 % | 0 % → 100 ; 5 % → 90 ; 10 % → 50 ; 15 % → 0 |
| Sel par portion | 25 % | 0 g → 100 ; 1,5 g → 60 ; 2,5 g → 0 |
| Fibres pour 100 kcal | 20 % | 0 → 0 ; 1,5 g → 100 |
| Végétaux protecteurs | 20 % | 0 % du poids cru → 0 ; 50 % → 100, avec bonus poisson gras (≥ 30 g/portion) et huile végétale (≥ 10 g/portion), malus viande transformée (≥ 30 g/portion) |

### Équilibre glycémique

| Composante | Poids | Points d'ancrage |
|---|---:|---|
| Sucres ajoutés estimés en % de l'énergie | 40 % | 0 % → 100 ; 5 % → 85 ; 10 % → 50 ; 15 % → 0 |
| Fibres pour 100 kcal | 30 % | 0 → 0 ; 1,5 g → 100 |
| Qualité des glucides | 30 % | part des glucides venant de légumes, légumineuses, céréales complètes et fruits ; 0 % → 0 ; 100 % → 100 ; valeur neutre 50 si la portion contient moins de 1 g de glucides |

L'index et la charge glycémiques ne sont pas calculés : Ciqual ne fournit pas d'index glycémique et la réponse dépend de la personne et du repas. Les fibres, la part de sucres ajoutés et la qualité des glucides sont des marqueurs indirects.

### Lire un 100/100 : repère atteint, pas perfection

Un score de **100/100** signifie que les trois composantes de l'axe atteignent leur maximum selon les points d'ancrage ci-dessus. Il ne signifie ni « zéro sucre », ni « risque de diabète nul », ni « aliment parfait ».

Le seuil de fibres pour 100/100 est fixé à **1,5 g/100 kcal**, ce qui correspond à **30 g de fibres par jour pour 2 000 kcal** (repère ANSES). Au-delà, le sous-score fibres reste plafonné à 100 : **plus de fibres ne fait jamais baisser le score**. Si on déplaçait ce plafond à 3 g/100 kcal (seuil « riche en fibres »), un même plat obtiendrait un score plus bas uniquement parce que la cible a changé, pas parce que sa qualité aurait diminué. Nous conservons donc le repère ANSES de 1,5 g/100 kcal.

Exemple du **ceviche de légumes** : par portion, il apporte 4,0 g de sucres totaux (environ 5,3 % de l'énergie, principalement des sucres naturels du pamplemousse), 5,2 g de fibres et 16,1 g de glucides. Cela donne 1,72 g de fibres pour 100 kcal, au-dessus du repère de 1,5 : la composante fibres vaut 100. Comme il n'y a pas de sucre ajouté (composante sucres = 100) et que les glucides viennent de légumes/fruits (qualité = 100), l'axe atteint 100. Les sucres naturels du fruit entier ne sont pas comptés comme sucres ajoutés/libres, conformément à la définition de l'OMS ; les sucres totaux restent affichés séparément. La recette est de plus signalée **estimation** car certaines quantités sont manquantes.

Les fibres ne sont pas équivalentes à l'index glycémique (IG) : certaines fibres solubles et visqueuses ralentissent l'absorption du glucose, tandis que les fibres insolubles des céréales ont souvent peu d'effet sur la glycémie postprandiale. L'OMS recommande de privilégier fibres, céréales complètes, légumes, fruits et légumineuses, mais conclut que les données sur l'IG et la charge glycémique sont insuffisantes pour une recommandation spécifique. L'axe « Équilibre glycémique » est donc un **indicateur indirect**, pas une mesure clinique du risque de diabète.

### Poids-satiété

| Composante | Poids | Points d'ancrage |
|---|---:|---|
| Densité énergétique (kcal/100 g) | 35 % | 0 → 100 ; 150 → 80 ; 250 → 50 ; 400 → 0 |
| Protéines + fibres pour 100 kcal | 35 % | 0 → 0 ; 4 g → 50 ; 8 g → 100 |
| Taille de portion par rapport à la référence du type de plat | 30 % | rapport 0 → 0 ; 0,5 → 0 ; 1 → 100 ; 1,5 → 100 ; 2 → 0 |

La portion de référence est indicative : entrée 200 g, apéritif 80 g, plat 350 g, dessert 125 g, petit-déjeuner 200 g, accompagnement 150 g, base 200 g. La satiété est une sensation individuelle complexe ; ce repère utilise des approximations (densité énergétique, protéines, fibres, volume).

### Pourquoi ce système ne « récompense » pas une petite portion très grasse

Un carré de beurre de 10 g contient environ 75 kcal, mais sa densité énergétique est très élevée, sa teneur en protéines et fibres est nulle et sa portion est très inférieure à une portion de plat : les repères **Cœur** et **Poids-satiété** restent bas. Un plat complet de 400 g contenant 15 g de beurre bénéficie de la dilution des saturés, des protéines, des fibres et de la portion. Les valeurs par 100 kcal servent à la qualité intrinsèque, tandis que la portion sert à la contribution réelle au repas.

## 3. Affichage et limites

- Sous le titre de la fiche, le bandeau compact est **un bouton cliquable** : il affiche les calories de la portion (`≈ 257 kcal`) et trois mini-barres avec des icônes — cœur pour **Cœur**, carré de sucre pour **Équilibre glycémique**, silhouette pour **Poids-satiété**. Toucher n'importe où sur le bandeau ouvre ou referme l'analyse détaillée. Le texte « / portion », les valeurs par portion et les explications n'apparaissent que dans l'analyse ouverte.
- Dans l'analyse détaillée, un point par repère sur une échelle commune 0–100, avec fond dégradé discret et libellé textuel (`à limiter`, `à équilibrer`, `favorable`).
- Un badge **Estimation** quand les portions sont estimées, que des quantités manquent ou que les sucres ajoutés sont déduits des ingrédients.
- Pas de points si les données sont insuffisantes ; par exemple une recette sans quantités exploitables affiche « analyse incomplète ».
- Les repères ne tiennent pas compte d'une allergie, d'une maladie chronique, d'un traitement, d'une grossesse, d'un trouble du comportement alimentaire ni des préférences personnelles. En cas de diabète, de maladie cardiovasculaire, de maladie rénale ou de poids problématique, l'avis d'un médecin ou d'un diététicien reste indispensable.

## 4. Sources et références possibles

### Données de composition

- **Ciqual 2025 — ANSES**, table de composition nutritionnelle des aliments : [ciqual.anses.fr](https://ciqual.anses.fr/). Données utilisées localement dans `data/ciqual.json`, licence Etalab 2.0.
- **USDA FoodData Central** : source de secours possible si un aliment manque dans Ciqual (non branchée à ce jour) : [fdc.nal.usda.gov](https://fdc.nal.usda.gov/).

### Repères de santé publique

- **Organisation mondiale de la santé (OMS)** : recommandations sur les sucres libres (< 10 % de l'énergie, cible < 5 %), les graisses saturées (< 10 % de l'énergie) et le sel (< 5 g/jour) : [who.int — healthy diet](https://www.who.int/news-room/fact-sheets/detail/healthy-diet).
- **Programme national nutrition santé (PNNS) / Santé publique France** : repères de consommation (fruits et légumes, fibres, sel, matières grasses) : [mangerbouger.fr](https://www.mangerbouger.fr/).
- **ANSES** : références nutritionnelles en vitamines et en minéraux et repères de consommation, dont 30 g de fibres par jour chez l'adulte : [anses.fr](https://www.anses.fr/).
- **OMS — Carbohydrate intake for adults and children (2023)** : recommande fibres, céréales complètes, légumes, fruits et légumineuses ; pas de recommandation spécifique sur l'IG/GL faute de preuves suffisantes : [PDF OMS](https://iris.who.int/bitstream/handle/10665/370420/9789240073593-eng.pdf).
- **The American Journal of Clinical Nutrition (2017)** : l'ajout de fibres à du pain blanc n'a pas modifié significativement la glycémie postprandiale ni l'IG du repas : [article](https://ajcn.nutrition.org/article/S0002-9165(22)04830-4/fulltext).
- **The Journal of Nutrition (2018)** : les fibres insolubles des céréales ont peu d'effet sur l'IG mais sont associées à un moindre risque de diabète de type 2 ; les fibres solubles visqueuses agissent sur la glycémie postprandiale : [article](https://jn.nutrition.org/article/S0022-3166(22)10872-2/fulltext).
- **Santé publique France — Nutri-Score** : questions-réponses scientifiques et techniques, pour les seuils de nutriments et la logique de plafonnement : [santepubliquefrance.fr](https://www.santepubliquefrance.fr/determinants-de-sante/nutrition-et-activite-physique/articles/nutri-score).

### Application aux recettes et pédagogie

- **DGS — bilan des études pilotes Nutri-Score en restauration (2023)** : méthode de calcul pour une recette par 100 g, avec parts comestibles et rendements de cuisson ; rappelle qu'on ne calcule pas de score moyen pour un menu : [PDF DGS](https://sante.gouv.fr/sites/sante-gouv/files/files-spip/pdf/bilan_etudes_pilotes_nutri-score_rhf.pdf).
- **Food a Fact of Life — Explore Food (Royaume-Uni)** : outil pédagogique qui présente les résultats par recette, pour 100 g et par portion, avec comparaison aux références : [foodafactoflife.org.uk](https://www.foodafactoflife.org.uk/cooking/nutritional-analysis).
- **VICI Restauration / GEMRCN — « Boulgour et petits légumes »** : exemple de bilan nutritionnel par portion avec % des apports nutritionnels conseillés (ANC) : [PDF exemple](https://www.vici-restauration.com/wp-content/uploads/2024/05/boulgour_petits_legumes_recette_GEMRCN_LC_2017_mai.pdf).
- **Révisé Diet — fiche technique BTS Diététique** : exemple de fiche technique avec poids brut/net, rendements, coût et apports : [revisediet.fr](https://revisediet.fr/fiches/c22-fiche-technique).
- **Tufts Food Compass** : score continu 1–100 pour 100 kcal, conçu aussi pour les plats mixtes ; inspiration pour la normalisation par calorie, sans être un standard officiel français : [tuftsfoodismedicine.org/food-compass](https://tuftsfoodismedicine.org/food-compass) et [méthodes](https://sites.tufts.edu/foodcompass/research/methods).
- **nutriRECIPE-Index** : index continu de qualité nutritionnelle des recettes par rapport à des valeurs de référence (BMC Nutrition, 2021) : [article](https://bmcnutr.biomedcentral.com/articles/10.1186/s40795-021-00483-7).
- **Un Jour, Une Recette — Score santé** et **Nutri-Guess** : exemples français d'application du Nutri-Score 2023 aux recettes maison, à titre pédagogique : [unjourunerecette.fr](https://unjourunerecette.fr/ujur-score) et [nutriguess.fr](https://nutriguess.fr/nutrition-pratique/nutri-score-recette-maison.html).

## 5. Version de la méthode

- Version des repères : `reperes-v1` (2027-01).
- Les seuils sont volontairement simples et documentés pour pouvoir être relus et ajustés. Toute modification des pondérations ou des ancrages doit être répercutée dans le script `.opencode/skills/nutrition/scripts/nutrition.py`, dans ce document et dans les valeurs `nutrition:` des fiches recettes.

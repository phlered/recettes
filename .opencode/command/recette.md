---
description: Crée une recette dans _recettes/ — depuis une URL de site de cuisine (/recette https://...), depuis un PDF de recette (/recette fichier.pdf), depuis une photo de recette (/recette photo.jpg), ou une fiche vierge à remplir (/recette Titre de la recette)
---

Tu crées une fiche de recette dans le projet **recettes** (site Jekyll), sans faire de commit ni de push (c'est le rôle de `/push`).

## Arguments reçus

`$ARGUMENTS`

Quatre cas possibles :

- **L'argument commence par `http://` ou `https://`** → mode **IMPORT** : récupère la recette depuis cette URL.
- **L'argument désigne un PDF** (se termine par `.pdf`, ou un chemin/PDF joint dans la conversation) → mode **PDF** : suis intégralement le skill **`recette-depuis-pdf`** (conversion du PDF en texte ou en images, lecture, extraction fidèle, recadrage éventuel de l'illustration, création de la fiche).
- **L'argument désigne une photo** (se termine par `.jpg`, `.jpeg`, `.png` ou `.webp`, ou est un chemin/une image jointe dans la conversation) → mode **PHOTO** : lis directement l'image avec l'outil Read, extrais la recette fidèlement, recadre l'illustration si besoin, crée la fiche et archive la photo en local (voir ci-dessous).
- **Sinon** → mode **VIERGE** : crée une fiche à remplir à la main, dont le titre est la chaîne reçue.
- Si l'argument est vide → pose **une seule question fermée** demandant soit une URL, soit un PDF ou une photo, soit un titre.

---

## Règles communes à tous les modes

- **Commandes shell** : pour éviter les demandes d'autorisation répétées, exécuter une seule commande simple par appel Bash, sans chaînage (`;`, `&&`, `||`), sans pipe (`|`) ni substitution de commande ; séparer les vérifications en appels distincts.

### Emplacement et nom de fichier

- Dossier : `_recettes/` (à la racine du projet courant).
- Nom de fichier : le **slug** du titre, en minuscules, sans accents, mots séparés par des underscores (`_`), uniquement `a-z0-9_`.
  Exemple : « Verrine de betterave rouge et St Môret » → `verrine_de_betterave_rouge_et_st_moret.md`.
  Pour obtenir le slug, tu peux utiliser le script Python existant si besoin : `python3 -c "import sys; sys.path.insert(0,'.'); from slugify import slugify; print(slugify('Titre'))"`.
- Si le fichier `_recettes/<slug>.md` existe déjà : **ne l'écrase pas**. Signale-le et pose une question fermée (choisir un autre nom ou annuler).

### Format de la fiche (conventions du site)

Structure exacte d'une fiche de recette du dépôt :

```markdown
---
layout: default
title: Titre de la recette
date: "AAAA-MM-JJ"
tags: [mot-clé1, mot-clé2, entrée, facile, rapide]
---

![illustration de la recette]({{ site.baseurl }}/images/<slug>.<ext>)

# Titre de la recette

## Ingrédients (N personnes)

-   100 g d'ingrédient
-   ...

## Préparation

1.  Première étape.
2.  ...

## Astuces

-   ...

[Source : Nom du site](https://url-source)
```

- Le front matter YAML commence et finit par `---`, sans indentation, et contient `layout: default`, `title:` (en texte simple, quotes si nécessaire), `date: "AAAA-MM-JJ"` (date du jour, sert au tri par date d'ajout sur l'accueil) et `tags:` sous forme de liste `[tag1, tag2, ...]` (minuscules, sans accents inutiles, inclure le type de plat : `entrée`, `plat principal`, `dessert`…).
- Les tags et le titre doivent refléter fidèlement le contenu ; ne pas inventer d'informations.
- Les sections sont en Markdown : `#` pour le titre, `##` pour `Ingrédients`, `Préparation`, `Astuces`. Listes à puces avec `-   `, étapes numérotées avec `1.  `.

### Image (dossier `images/` du projet)

- Le site référence les images par `![illustration de la recette]({{ site.baseurl }}/images/<slug>.<ext>)` — c'est cette **ligne Markdown** (et non un champ YAML) qui affiche l'image.
- L'image est stockée à la racine du projet dans `images/`, avec le même nom de base que le `.md`.

### Thèmes de la recette (`_data/themes.yml`)

- Après avoir créé la fiche, ajoute une ligne `<slug>: [theme1, theme2]` dans `_data/themes.yml` (à la racine du projet), avec le **slug** exact du fichier `.md`, en la rangeant à sa place alphabétique.
- Vocabulaire officiel (minuscules, sans accents, uniquement ces clés) :
  - **type** : `entree`, `aperitif`, `plat`, `dessert`, `petit_dejeuner`, `accompagnement`, `base` ;
  - **spécificités** : `vegetarien`, `vegan` (ajouter aussi `vegetarien`), `viande`, `poisson`, `saison`.
- Exemples : `tarte_aux_oignons: [plat, vegetarien]`, `mendiants: [dessert, saison]`.
- Choisis les thèmes fidèlement d'après le titre, les ingrédients et les tags, sans rien inventer : `viande`/`poisson` d'après les ingrédients ; `saison` si la recette est de saison ou de fête (noël, automne, estivale, châtaigne, potimarron, citrouille…).
- Ne modifie aucune autre ligne de `_data/themes.yml`.
- **Mode VIERGE** : n'ajoute pas de ligne dans `_data/themes.yml` tant que la fiche est vide (les thèmes seront ajoutés quand elle sera remplie).

---

## Mode IMPORT (argument = URL)

1. **Récupère la page** avec l'outil de récupération web (format markdown). Si la récupération échoue ou ne contient pas de recette exploitable, signale-le brièvement et arrête-toi.
2. **Extrais fidèlement** : titre, nombre de portions, ingrédients avec quantités, étapes de préparation, notes/astuces éventuelles, URL de l'image principale (photo du plat). Ne recopie PAS la pub, les menus, les commentaires ni les réseaux sociaux.
3. **Adapte la mise en forme** au format du site ci-dessus, **sans modifier le fond** : garde les quantités et les étapes telles quelles. Mets le titre de la recette en premier titre `#`.
4. **Télécharge l'image principale** dans `images/<slug>.<ext>` avec `curl -L -s -o ... "<url-image>"` :
   - choisis l'extension d'après le type réel du fichier (vérifie avec `file images/<slug>.<ext>` ; `.jpg` par défaut, `.png`/`.jpeg` si c'est le cas) ;
   - si aucune image exploitable n'est trouvée ou si le téléchargement échoue, ne mets pas de ligne image cassée : omets la ligne image et signale-le dans la réponse finale.
   - n'écrase pas une image existante.
5. **Écris la fiche** `_recettes/<slug>.md` (outil d'écriture), avec en bas le lien de source : `[Source : <nom du site>](<url>)`.
6. Ajoute une section `## Astuces` seulement si la page fournit des conseils (ou pour une note utile comme « multiplier les quantités » si la recette est indiquée « pour 1 personne »).
7. **Vérifie** ensuite : le front matter est valide, le titre et le fichier image existent, la ligne image pointe vers le bon nom, et la ligne de thèmes a été ajoutée dans `_data/themes.yml`.

---

## Mode PHOTO (argument = image .jpg/.jpeg/.png/.webp, ou image jointe)

1. **Ouvre l'image** avec l'outil Read (chemins locaux). Si l'image est jointe dans la conversation et directement visible, exploite-la ; si un nom de fichier est donné, retrouve-le avec `mdfind -name "<nom.jpg>"` (en cas d'échec, demande le chemin à l'utilisateur). Si nécessaire, vérifie son type/format avec `file` ou ses dimensions avec `magick identify`.
2. **Extrais fidèlement** : titre, nombre de portions, temps (préparation, cuisson, repos), ingrédients avec quantités, étapes de préparation dans l'ordre, notes/astuces éventuelles. Ignore : publicité, menus, commentaires, réseaux sociaux, mentions légales. Si un passage est illisible ou ambigu, signale-le à l'utilisateur plutôt que de l'inventer.
3. **Illustration** (photo du plat) :
   - si la photo montre le plat sans texte incrusté : copie-la telle quelle dans `images/<slug>.<ext>` (même extension que l'original ; `cp`, sans jamais écraser une image existante — sinon choisis un autre nom ou demande) ;
   - si la photo est une page de magazine ou un visuel avec du texte incrusté : recadre une zone propre avec `magick` (exemple : `magick "<page.png>" -crop 388x560+854+130 +repage -quality 90 "images/<slug>.jpg"`, format largeur x hauteur + x + y) puis **vérifie visuellement le résultat avec Read** avant de l'utiliser ;
   - si aucune zone propre n'est exploitable, ne mets pas de ligne image cassée : omets la ligne image et signale « aucune image » dans la réponse finale.
4. **Archive la photo originale en local (non publiée)** : `cp "<chemin-photo>" "pdfs/<slug>.<ext>"` (dossier `pdfs/` ignoré par Git et exclu de Jekyll ; ne jamais l'écraser — s'il existe déjà, prévenir et demander). Ne jamais publier la photo source ni l'ajouter à Git.
5. **Écris la fiche** `_recettes/<slug>.md` (outil d'écriture) au format du site, avec la ligne image `![illustration de la recette]({{ site.baseurl }}/images/<slug>.<ext>)` si l'image existe et en bas, comme en mode PDF, **pas de ligne `Source`** ni de mention de magazine/site (sauf demande explicite de l'utilisateur). Ajoute une section `## Astuces` si la photo en contient (ou note utile comme « multiplier les quantités » pour 1 personne).
6. Ajoute la ligne de thèmes dans `_data/themes.yml` comme indiqué dans les règles communes.
7. **Vérifie** ensuite : le front matter est valide, le titre et le fichier image existent (si ligne image), la ligne image pointe vers le bon nom, l'original est bien dans `pdfs/` (non suivi par Git), et la ligne de thèmes a été ajoutée dans `_data/themes.yml`.

---

## Mode VIERGE (argument = titre)

1. Détermine le slug à partir du titre fourni.
2. Crée `_recettes/<slug>.md` avec la structure ci-dessous, **sans rien inventer** : les sections restent vides, prêtes à être remplies à la main par l'utilisateur :

```markdown
---
layout: default
title: <Titre fourni>
date: "AAAA-MM-JJ"
tags: [à compléter]
---

# <Titre fourni>

## Ingrédients (4 personnes)

-   

## Préparation

1.  

## Astuces

-   

## Source

- 
```

   - Tu peux ajouter en commentaire HTML discret, sans l'activer, le rappel de l'image : `<!-- Image : ![illustration de la recette]({{ site.baseurl }}/images/<slug>.jpg) -->`.
   - Ne crée pas d'image ni de ligne image active tant que l'image n'existe pas.
3. Vérifie que le fichier a bien été créé.

---

## Réponse finale

Réponds de façon très courte :

- **Import** : `Recette « <Titre> » créée : _recettes/<slug>.md` + mention de l'image (`image : images/<slug>.<ext>` ou « aucune image »). Indique que `/push` permet de la publier.
- **Photo** : `Recette « <Titre> » créée : _recettes/<slug>.md` + mention de l'image (`image : images/<slug>.<ext>` ou « aucune image ») + mention de la photo archivée en local (`photo locale : pdfs/<slug>.<ext>`, non publiée) + rappel que `/push` permet de publier.
- **Vierge** : `Fiche vierge créée : _recettes/<slug>.md` (à remplir, puis `/push` pour publier).

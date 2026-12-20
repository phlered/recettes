---
description: Crée une recette dans _recettes/ — depuis une URL de site de cuisine (/recette https://...), depuis un PDF de recette (/recette fichier.pdf), ou une fiche vierge à remplir (/recette Titre de la recette)
---

Tu crées une fiche de recette dans le projet **recettes** (site Jekyll), sans faire de commit ni de push (c'est le rôle de `/push`).

## Arguments reçus

`$ARGUMENTS`

Trois cas possibles :

- **L'argument commence par `http://` ou `https://`** → mode **IMPORT** : récupère la recette depuis cette URL.
- **L'argument désigne un PDF** (se termine par `.pdf`, ou un chemin/PDF joint dans la conversation) → mode **PDF** : suis intégralement le skill **`recette-depuis-pdf`** (conversion du PDF en texte ou en images, lecture, extraction fidèle, recadrage éventuel de l'illustration, création de la fiche).
- **Sinon** → mode **VIERGE** : crée une fiche à remplir à la main, dont le titre est la chaîne reçue.
- Si l'argument est vide → pose **une seule question fermée** demandant soit une URL, soit un PDF, soit un titre.

---

## Règles communes aux deux modes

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
7. **Vérifie** ensuite : le front matter est valide, le titre et le fichier image existent, et la ligne image pointe vers le bon nom.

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
- **Vierge** : `Fiche vierge créée : _recettes/<slug>.md` (à remplir, puis `/push` pour publier).

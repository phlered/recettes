---
name: recette-depuis-pdf
description: Crée une fiche de recette du projet recettes à partir d'un PDF, d'un scan ou d'une photo de magazine/recette (y compris PDF image sans texte). Utiliser quand l'utilisateur fournit un PDF de recette (ex. « recette [PDF] », « recette fichier.pdf ») ou quand un PDF est joint et que le modèle ne peut pas le lire directement.
---

# Recette depuis un PDF (scan ou texte)

Ce skill décrit la méthode éprouvée pour transformer un PDF de recette (magazine scanné, capture, recette téléchargée) en fiche Markdown du projet **recettes**, sans rien perdre ni inventer.

## 1. Localiser le fichier et prévenir l'utilisateur

- Si un PDF a été joint dans la conversation et que la lecture directe échoue (`this model does not support pdf input`), **ne pas abandonner** : informer brièvement l'utilisateur que le PDF ne se lit pas directement, puis le convertir localement.
- Si l'utilisateur mentionne seulement un nom de fichier (ex. `lasagne.pdf`), le retrouver avec :
  ```bash
  mdfind -name "nom_du_fichier.pdf"
  ```
  (commande déjà autorisée dans ce projet ; en cas d'échec, demander le chemin à l'utilisateur plutôt que de lancer d'autres commandes de recherche).

## 2. Extraire le contenu du PDF — une seule commande

Tout est fait par le script du skill, en **un seul appel** (déjà autorisé, aucune confirmation demandée) :

```bash
bash .opencode/skills/recette-depuis-pdf/scripts/pdf-pages.sh "<chemin-du-fichier.pdf>"
```

Il crée un dossier temporaire sous `$TMPDIR/opencode/recette-pdf.XXXXXXXX`, essaie d'extraire le texte puis, si le PDF est un scan sans texte, convertit les pages en PNG à 150 dpi. Sa sortie contient des lignes `CLE=VALEUR` :

- `TEMP_DIR=...` : le dossier temporaire à conserver (le transmettre tel quel au script de nettoyage à la fin) ;
- `INFO: ...` : titre / nombre de pages / taille des pages du PDF ;
- `TEXTE_CARACTERES=N` puis `MODE=texte` et `TEXTE=...` si le PDF contient une couche de texte lisible → **lire ce fichier avec Read** et utiliser son contenu, sans passer par les images ;
- sinon `MODE=images` et une ligne `PAGE=<chemin.png> <largeur>x<hauteur>` par page → **lire les images avec l'outil Read**.

Pour une image de magazine, la recette peut ne concerner qu'une page : les pages annexes (pub, sommaire) peuvent être ignorées après vérification rapide.

Si le texte d'une page s'avère trop petit pour être lu, relancer le script avec un dpi plus élevé (2ᵉ argument, ex. `250`) : `...pdf-pages.sh "<fichier.pdf>" 250`.

Notes pratiques :
- 150 dpi suffit en général pour lire un texte de magazine (A4 ≈ 1240×1754 px). Monter à 200–250 dpi si un petit texte est illisible.
- Le script utilise `pdftotext`, `pdftoppm`, `pdfinfo` (poppler) et `magick identify` (ImageMagick).
- Ne pas lancer de commandes shell non autorisées sans nécessité : le projet `recettes` a une liste blanche (`.opencode/opencode.json`) qui autorise `mdfind`, `ls`, `pdfinfo`, `pdftotext`, `pdftoppm`, `magick` et les scripts `pdf-pages.sh` / `pdf-cleanup.sh` ; le reste (git, curl, rm…) demande une confirmation.

## 3. Extraire fidèlement la recette

Une fois la page lue visuellement, relever **sans rien inventer** :

- **Titre** de la recette (enlever les mots de couverture publicitaire : « on allège l'hiver », etc.).
- **Nombre de portions**, temps (préparation, cuisson, repos) s'ils sont indiqués.
- **Ingrédients** avec quantités exactes, en distinguant les sous-préparations (ex. « Pour la béchamel ») si le document le fait.
- **Étapes** de préparation dans l'ordre, avec températures et durées.
- **Notes / astuces** (« MALIN », encadrés conseils) et **source** (nom du magazine, numéro, page, ou URL/marque si présente).
- Ignorer : publicité, titres de rubrique hors sujet, mentions légales, crédits photo non utiles.

Si un passage est ambigu ou illisible, le signaler à l'utilisateur plutôt que de l'inventer.

## 4. Illustration (image de la fiche)

- Si la page contient une belle photo du plat exploitable :
  - **ne pas utiliser la page entière** (texte et publicité par-dessus) : **recadrer** une zone propre avec ImageMagick, puis **vérifier le résultat visuellement** avec Read avant de l'utiliser ;
  - choisir les coordonnées après avoir estimé la taille avec la ligne `PAGE=` du script (ou `magick identify`) et en visualisant la page ;
  - exemple de recadrage (commande `magick` déjà autorisée) :
    ```bash
    magick "<chemin-page.png>" -crop 388x560+854+130 +repage -quality 90 "images/<slug>.jpg"
    ```
    (format : largeur x hauteur + x + y ; pour un test, écrire d'abord dans le dossier temporaire).
- Si aucune photo propre n'existe (photo recouverte de texte partout, illustration seule, etc.), **ne pas mettre de ligne image cassée** : omettre la ligne image et signaler « aucune image » dans la réponse finale.
- Destination : `images/<slug>.jpg` (même nom de base que la fiche). Ne jamais écraser une image existante avec le même nom : choisir un autre nom ou demander.
- La ligne Markdown correspondante, juste après le front matter, est :
  `![illustration de la recette]({{ site.baseurl }}/images/<slug>.jpg)`

## 5. Créer la fiche `_recettes/<slug>.md`

- **Slug** : minuscules, sans accents, séparé par des underscores, uniquement `a-z0-9_`. Le construire directement à partir du titre (ex. « Verrine de betterave rouge et St Môret » → `verrine_de_betterave_rouge_et_st_moret`) ; ne pas invoquer Python pour cela. Le plus important est que le `.md` et l'image partagent la même base.
- **Ne pas écraser** une fiche existante : si `_recettes/<slug>.md` existe, prévenir et demander.
- Respecter strictement le format du dépôt :

```markdown
---
layout: default
title: Titre de la recette
tags: [mot-clé1, mot-clé2, plat principal, facile]
---

![illustration de la recette]({{ site.baseurl }}/images/<slug>.jpg)

# Titre de la recette

**Pour 4 personnes** — Préparation 25 min — Cuisson 45 min — Repos 5 min

## Ingrédients

-   600 g de courge butternut
-   ...

**Pour la béchamel :**

-   50 cl de lait demi-écrémé
-   ...

## Préparation

1.  Première étape.
2.  ...

## Astuces

-   Astuce éventuelle.

[Source : Nom du magazine – numéro, page](URL si disponible)
```

Règles de rédaction :
- front matter YAML entre `---`, sans indentation ; `layout: default`, `title:`, `tags: [ ... ]` (inclure le type de plat : `entrée`, `plat principal`, `dessert` ;
  ajouter `végétarien` si pertinent).
- sections Markdown : `#` pour le titre, `##` pour `Ingrédients`, `Préparation`, `Astuces` ; listes `-   ` et étapes numérotées `1.  `.
- La source issue d'un magazine sans URL peut s'écrire en texte simple : `Source : Vital Food – hiver 2026/2027, p. 36` (ou seulement le texte entre crochets si une URL est connue).
- Ne pas ajouter de sections inutiles ni de champ YAML inventé.

## 6. Vérifier puis conclure

1. Relire le fichier créé (front matter valide, pas d'information inventée, image existante si la ligne est présente).
2. Nettoyer le dossier temporaire avec le script dédié (déjà autorisé, sans confirmation), en passant le `TEMP_DIR` reçu du script :
   ```bash
   bash .opencode/skills/recette-depuis-pdf/scripts/pdf-cleanup.sh "<TEMP_DIR>"
   ```
3. **Ne pas commiter ni pousser** : la publication se fait ensuite via `/push`.
4. Réponse finale courte :
   `Recette « <Titre> » créée : _recettes/<slug>.md` + mention de l'image (`image : images/<slug>.jpg` ou « aucune image ») + rappel que `/push` permet de publier.

## Pièges déjà rencontrés

- Un PDF de magazine exporté depuis un lecteur en ligne (Cafeyn, etc.) est souvent **une image pure** : `pdftotext` renvoie une page vide → passer directement par `pdftoppm`.
- Le titre du document PDF (`pdfinfo`) est souvent une URL de lecteur, pas le titre de la recette : se fier à ce qui est écrit sur la page.
- Sur une photo de magazine, le texte est incrusté sur l'image : un recadrage naïf peut inclure des lettres ou des blocs de texte ; toujours vérifier l'image finale avec Read.
- Les quantités peuvent être pour 1 personne ou pour 4 : respecter le document ou adapter avec une note explicite (ne pas modifier les quantités en silence).
- Si le PDF fait plusieurs pages et que la recette débute sur une page et continue sur la suivante, lire toutes les pages utiles avant d'écrire.

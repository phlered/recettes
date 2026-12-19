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
  mdfind -name "nom_du_fichier.pdf" | head
  # ou dans le projet :
  find . ~/Downloads ~/Desktop ~/Documents -maxdepth 3 -iname "*mot*clef*.pdf" 2>/dev/null | head
  ```
- Vérifier que les outils nécessaires sont présents :
  ```bash
  which pdftotext pdftoppm pdfinfo magick qlmanage sips
  ```
  (`poppler` fournit `pdftotext`, `pdftoppm`, `pdfinfo` ; `magick` = ImageMagick.)

## 2. Extraire le contenu du PDF

### Cas A — Le PDF contient une couche de texte

```bash
pdftotext -layout "fichier.pdf" -
```

Si le résultat affiche du texte lisible : l'utiliser directement (en le relisant, `-layout` garde une mise en page proche du document). Inutile de passer par les images.

### Cas B — PDF scanné / image (texte vide ou quasi vide)

C'est fréquent avec les magazines. Ne pas insister avec `pdftotext` ; convertir les pages en images :

```bash
pdfinfo "fichier.pdf" | grep -E 'Pages|Page size'
tmp="$(mktemp -d)"
pdftoppm -r 150 -png "fichier.pdf" "$tmp/page"
ls "$tmp"
```

Puis **lire chaque image avec l'outil Read** (il accepte les PNG/JPG et les renvoie visuellement). Pour un magazine, la recette peut ne concerner qu'une page : les pages annexes (pub, sommaire) peuvent être ignorées après vérification rapide.

Notes pratiques :
- 150 dpi suffit en général pour lire un texte de magazine (A4 ≈ 1240×1754 px). Monter à 200–250 dpi si un petit texte est illisible.
- Si `pdftoppm` n'est pas disponible : `qlmanage -t -s 2400 -o "$tmp" "fichier.pdf"` ou `sips -s format png "fichier.pdf" --out "$tmp/page.png"` (souvent moins fiable pour le multi-page).
- Le dossier temporaire `tmp` est à supprimer à la fin (`rm -rf "$tmp"`).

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
  - choisir les coordonnées après avoir estimé la taille avec `magick identify page-1.png` et en visualisant la page ;
  - exemple de recadrage :
    ```bash
    magick "$tmp/page-1.png" -crop 388x560+854+130 +repage -quality 90 "images/<slug>.jpg"
    ```
    (format : largeur x hauteur + x + y).
- Si aucune photo propre n'existe (photo recouverte de texte partout, illustration seule, etc.), **ne pas mettre de ligne image cassée** : omettre la ligne image et signaler « aucune image » dans la réponse finale.
- Destination : `images/<slug>.jpg` (même nom de base que la fiche). Ne jamais écraser une image existante avec le même nom : choisir un autre nom ou demander.
- La ligne Markdown correspondante, juste après le front matter, est :
  `![illustration de la recette]({{ site.baseurl }}/images/<slug>.jpg)`

## 5. Créer la fiche `_recettes/<slug>.md`

- **Slug** : minuscules, sans accents, séparé par des underscores, uniquement `a-z0-9_`. Utiliser le script existant si besoin :
  ```bash
  python3 -c "import sys; sys.path.insert(0,'.'); from slugify import slugify; print(slugify('Titre de la recette'))"
  ```
  (ou nom de fichier court cohérent ; le plus important est que le `.md` et l'image partagent la même base).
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
2. Nettoyer les fichiers temporaires (`rm -rf "$tmp"`).
3. **Ne pas commiter ni pousser** : la publication se fait ensuite via `/push`.
4. Réponse finale courte :
   `Recette « <Titre> » créée : _recettes/<slug>.md` + mention de l'image (`image : images/<slug>.jpg` ou « aucune image ») + rappel que `/push` permet de publier.

## Pièges déjà rencontrés

- Un PDF de magazine exporté depuis un lecteur en ligne (Cafeyn, etc.) est souvent **une image pure** : `pdftotext` renvoie une page vide → passer directement par `pdftoppm`.
- Le titre du document PDF (`pdfinfo`) est souvent une URL de lecteur, pas le titre de la recette : se fier à ce qui est écrit sur la page.
- Sur une photo de magazine, le texte est incrusté sur l'image : un recadrage naïf peut inclure des lettres ou des blocs de texte ; toujours vérifier l'image finale avec Read.
- Les quantités peuvent être pour 1 personne ou pour 4 : respecter le document ou adapter avec une note explicite (ne pas modifier les quantités en silence).
- Si le PDF fait plusieurs pages et que la recette débute sur une page et continue sur la suivante, lire toutes les pages utiles avant d'écrire.

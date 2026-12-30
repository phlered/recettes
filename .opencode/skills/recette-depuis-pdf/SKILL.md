---
name: recette-depuis-pdf
description: Crée une fiche de recette du projet recettes à partir d'un PDF, d'un scan ou d'une photo de magazine/recette (y compris PDF image sans texte). Utiliser quand l'utilisateur fournit un PDF de recette (ex. « recette [PDF] », « recette fichier.pdf »), une photo de recette directement (.jpg, .jpeg, .png, .webp) ou quand un PDF est joint et que le modèle ne peut pas le lire directement.
---

# Recette depuis un PDF (scan ou texte)

Ce skill décrit la méthode éprouvée pour transformer un PDF de recette (magazine scanné, capture, recette téléchargée) en fiche Markdown du projet **recettes**, sans rien perdre ni inventer.

> **Image directe (`.jpg`, `.jpeg`, `.png`, `.webp`)** : si l'entrée est une photo et non un PDF, ne pas passer par le script `pdf-pages.sh`. Lire l'image directement avec l'outil Read, puis appliquer les étapes 3 à 7 de ce skill (recadrage éventuel avec `magick`, archivage local de l'original dans `pdfs/<slug>.<ext>` sans écrasement, création de la fiche). Voir le mode PHOTO de la commande `/recette`.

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

Il crée un dossier temporaire sous `$TMPDIR/opencode/recette-pdf.XXXXXXXX`, essaie d'extraire le texte puis, si le PDF est un scan sans texte, convertit les pages en PNG à 150 dpi **et génère aussi la version 300 dpi pour le recadrage**. Sa sortie contient des lignes `CLE=VALEUR` :

- `TEMP_DIR=...` : le dossier temporaire à conserver (le transmettre tel quel au script de nettoyage à la fin) ;
- `INFO: ...` : titre / nombre de pages / taille des pages du PDF ;
- `TEXTE_CARACTERES=N` puis `MODE=texte` et `TEXTE=...` si le PDF contient une couche de texte lisible → **lire ce fichier avec Read** et utiliser son contenu, sans passer par les images ;
- sinon `MODE=images` et une ligne `PAGE=<chemin.png> <largeur>x<hauteur>` par page → **lire les images avec l'outil Read** ;
- `HI=<chemin.png>` : version 300 dpi déjà prête pour le recadrage de l'illustration → l'utiliser directement avec `magick`, sans relancer `pdftoppm`.

Pour une image de magazine, la recette peut ne concerner qu'une page : les pages annexes (pub, sommaire) peuvent être ignorées après vérification rapide.

Si le texte d'une page s'avère trop petit pour être lu, relancer le script avec un dpi plus élevé (2ᵉ argument, ex. `250`) : `...pdf-pages.sh "<fichier.pdf>" 250`.

Notes pratiques :
- 150 dpi suffit en général pour lire un texte de magazine (A4 ≈ 1240×1754 px). Pour un petit texte illisible, relancer avec un dpi plus élevé ou lire directement le fichier `HI`.
- **Vitesse — limiter les lectures d'images** : chaque `Read` d'image coûte cher en temps (vision). Lire la page une seule fois, en déduire les coordonnées du recadrage, produire le recadrage **définitif** avec `HI`, puis ne faire **qu'une seule lecture de vérification** du résultat. N'enchaîner des essais successifs que si le résultat contient encore du texte incrusté ou un bord blanc.
- **Vitesse — contexte** : dans une longue conversation (beaucoup d'images/PDF déjà lus), le temps de réponse augmente. Pour un lot de recettes, ouvrir une nouvelle session ou compacter avant de commencer.
- Le script utilise `pdftotext`, `pdftoppm`, `pdfinfo` (poppler) et `magick identify` (ImageMagick).
- Ne pas lancer de commandes shell non autorisées sans nécessité : le projet `recettes` a une liste blanche (`.opencode/opencode.json`) qui autorise `mdfind`, `ls`, `cp`, `grep`, `file`, `pdfinfo`, `pdftotext`, `pdftoppm`, `magick`, `git status/log/diff` et les scripts `pdf-pages.sh` / `pdf-cleanup.sh` ; le reste (git add/commit/push, curl, rm…) demande une confirmation.
- **Éviter les demandes d'autorisation répétées** : lancer **une seule commande simple par appel Bash**, sans chaînage (`;`, `&&`, `||`), sans pipe (`|`) ni substitution de commande ; faire les vérifications dans des appels séparés (`ls`, puis `git status --short`, etc.). Une ligne composée ne correspond à aucun motif autorisé et déclenche une confirmation.

## 3. Extraire fidèlement la recette

Une fois la page lue visuellement, relever **sans rien inventer** :

- **Titre** de la recette (enlever les mots de couverture publicitaire : « on allège l'hiver », etc.).
- **Nombre de portions**, temps (préparation, cuisson, repos) s'ils sont indiqués.
- **Ingrédients** avec quantités exactes, en distinguant les sous-préparations (ex. « Pour la béchamel ») si le document le fait.
- **Étapes** de préparation dans l'ordre, avec températures et durées.
- **Notes / astuces** (« MALIN », encadrés conseils) et **source** (nom du magazine, numéro, page, ou URL/marque si présente) : la source sert seulement à ta compréhension, **elle ne doit pas être publiée dans la fiche** (voir section 5).
- Ignorer : publicité, titres de rubrique hors sujet, mentions légales, crédits photo non utiles.

Si un passage est ambigu ou illisible, le signaler à l'utilisateur plutôt que de l'inventer.

## 4. Illustration (image de la fiche)

- Si la page contient une belle photo du plat exploitable :
  - **ne pas utiliser la page entière** (texte et publicité par-dessus) : **recadrer** une zone propre avec ImageMagick, puis **vérifier le résultat visuellement** avec Read avant de l'utiliser ;
  - choisir les coordonnées après avoir estimé la taille avec la ligne `PAGE=` du script et en visualisant la page une seule fois ;
  - partir du fichier `HI=` (300 dpi, environ 2× les coordonnées de `PAGE=`) et écrire directement le recadrage final dans le dossier temporaire, puis une seule vérification Read ;
  - exemple de recadrage (commande `magick` déjà autorisée) :
    ```bash
    magick "<chemin-HI.png>" -crop 388x560+854+130 +repage -resize 800x -quality 90 "<tmp>/crop.jpg"
    ```
    (format : largeur x hauteur + x + y).
- Si aucune photo propre n'existe (photo recouverte de texte partout, illustration seule, etc.), **ne pas mettre de ligne image cassée** : omettre la ligne image et signaler « aucune image » dans la réponse finale.
- Destination : `images/<slug>.jpg` (même nom de base que la fiche). Ne jamais écraser une image existante avec le même nom : choisir un autre nom ou demander.
- La ligne Markdown correspondante, juste après le front matter, est :
  `![illustration de la recette]({{ site.baseurl }}/images/<slug>.jpg)`

## 5. Archiver le PDF original en local (non publié)

Pour des raisons de droits d'auteur, le PDF source est conservé **uniquement en local** dans le projet : il ne doit **jamais** être publié sur le site ni poussé sur GitHub.

1. **Copier le PDF original** (pas de déplacement : le fichier d'origine reste intact) dans le dossier local `pdfs/` du projet, avec le même slug que la fiche :
   ```bash
   cp "<chemin-du-fichier.pdf>" "pdfs/<slug>.pdf"
   ```
   (commande `cp` déjà autorisée ; le dossier `pdfs/` existe à la racine du dépôt. Ne jamais écraser un PDF existant : s'il existe déjà, prévenir l'utilisateur et demander.)
2. Le dossier `pdfs/` est **ignoré par Git** (`.gitignore`) et **exclu de Jekyll** (`_config.yml`) : ne jamais forcer son ajout (`git add -f` interdit) et ne jamais le publier.
3. **Ne pas publier la source dans la fiche** : pas de ligne `Source`, pas de lien vers le PDF, pas de mention de l'URL du lecteur (Cafeyn, etc.). Le label de source relevé à l'étape 3 reste purement informatif pour l'échange avec l'utilisateur.
4. Ne pas modifier le site (layout, CSS, configuration) pour ce workflow : la fiche reste une recette Markdown autonome avec son image.

## 6. Créer la fiche `_recettes/<slug>.md`

- **Slug** : minuscules, sans accents, séparé par des underscores, uniquement `a-z0-9_`. Le construire directement à partir du titre (ex. « Verrine de betterave rouge et St Môret » → `verrine_de_betterave_rouge_et_st_moret`) ; ne pas invoquer Python pour cela. Le plus important est que le `.md` et l'image partagent la même base.
- **Ne pas écraser** une fiche existante : si `_recettes/<slug>.md` existe, prévenir et demander.
- Respecter strictement le format du dépôt :

```markdown
---
layout: default
title: Titre de la recette
date: "AAAA-MM-JJ"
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
```

Règles de rédaction :
- front matter YAML entre `---`, sans indentation ; `layout: default`, `title:`, `date: "AAAA-MM-JJ"` (date du jour, sert au tri par date d'ajout sur l'accueil), `tags: [ ... ]` (inclure le type de plat : `entrée`, `plat principal`, `dessert` ;
  ajouter `végétarien` si pertinent).
- sections Markdown : `#` pour le titre, `##` pour `Ingrédients`, `Préparation`, `Astuces` ; listes `-   ` et étapes numérotées `1.  `.
- **Aucune ligne `Source`, aucun lien vers le PDF, aucune citation de magazine** dans la fiche publiée (droits d'auteur).
- Ne pas ajouter de sections inutiles ni de champ YAML inventé.

## 7. Vérifier puis conclure

1. Relire le fichier créé (front matter valide, pas d'information inventée, image existante si la ligne est présente, **aucune ligne Source / lien vers le PDF**).
2. Vérifier que le PDF archivé existe bien en local dans `pdfs/<slug>.pdf` (`ls -la "pdfs/<slug>.pdf"`) et qu'il n'est pas suivi par Git (`git status --short` ne doit pas le montrer).
3. Nettoyer le dossier temporaire avec le script dédié (déjà autorisé, sans confirmation), en passant le `TEMP_DIR` reçu du script :
   ```bash
   bash .opencode/skills/recette-depuis-pdf/scripts/pdf-cleanup.sh "<TEMP_DIR>"
   ```
4. **Ne pas commiter ni pousser** : la publication se fait ensuite via `/push` (qui ne publie que `_recettes` et `images`, jamais `pdfs/`).
5. Réponse finale courte :
   `Recette « <Titre> » créée : _recettes/<slug>.md` + mention de l'image (`image : images/<slug>.jpg` ou « aucune image ») + mention du PDF archivé en local (`pdf local : pdfs/<slug>.pdf`, non publié) + rappel que `/push` permet de publier.

## Pièges déjà rencontrés

- Un PDF de magazine exporté depuis un lecteur en ligne (Cafeyn, etc.) est souvent **une image pure** : `pdftotext` renvoie une page vide → passer directement par `pdftoppm`.
- Le titre du document PDF (`pdfinfo`) est souvent une URL de lecteur, pas le titre de la recette : se fier à ce qui est écrit sur la page.
- Sur une photo de magazine, le texte est incrusté sur l'image : un recadrage naïf peut inclure des lettres ou des blocs de texte ; toujours vérifier l'image finale avec Read.
- Les quantités peuvent être pour 1 personne ou pour 4 : respecter le document ou adapter avec une note explicite (ne pas modifier les quantités en silence).
- Si le PDF fait plusieurs pages et que la recette débute sur une page et continue sur la suivante, lire toutes les pages utiles avant d'écrire.

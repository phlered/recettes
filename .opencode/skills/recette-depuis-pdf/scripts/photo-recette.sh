#!/usr/bin/env bash
# Ajoute une photo à une fiche de recette du projet recettes.
# Usage : bash .opencode/skills/recette-depuis-pdf/scripts/photo-recette.sh <slug> <chemin-image>

set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "Usage : bash .opencode/skills/recette-depuis-pdf/scripts/photo-recette.sh <slug> <chemin-image>"
  exit 1
fi

# Se placer à la racine du projet recettes (limite toutes les écritures à ce dossier)
root="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$root"

slug="$1"
src="$2"

if ! [[ "$slug" =~ ^[a-z0-9_]+$ ]]; then
  echo "Erreur : slug invalide (a-z0-9_ uniquement) : $slug"
  exit 1
fi

md="_recettes/$slug.md"
if [ ! -f "$md" ]; then
  echo "Erreur : fiche introuvable : $md"
  exit 1
fi

if [ ! -f "$src" ]; then
  echo "Erreur : image introuvable : $src"
  exit 1
fi

lower="$(printf '%s' "$src" | tr '[:upper:]' '[:lower:]')"
case "$lower" in
  *.jpg)  ext="jpg" ;;
  *.jpeg) ext="jpeg" ;;
  *.png)  ext="png" ;;
  *.webp) ext="webp" ;;
  *)
    echo "Erreur : extension non supportée ($src). Utiliser .jpg, .jpeg, .png ou .webp."
    exit 1
    ;;
esac

if [ -e "images/$slug.$ext" ] || [ -e "pdfs/$slug.$ext" ]; then
  echo "Erreur : images/$slug.$ext ou pdfs/$slug.$ext existe déjà (pas d'écrasement)."
  exit 1
fi

cp "$src" "images/$slug.$ext"
cp "$src" "pdfs/$slug.$ext"

python3 - "$md" "$slug" "$ext" <<'PY'
import re
import sys

md_path, slug, ext = sys.argv[1], sys.argv[2], sys.argv[3]
with open(md_path, encoding="utf-8") as fh:
    lines = fh.read().splitlines()

image_line = f"![illustration de la recette]({{{{ site.baseurl }}}}/images/{slug}.{ext})"

replaced = False
for i, line in enumerate(lines):
    if re.match(r"^\s*<!--\s*Image\s*:", line):
        lines[i] = image_line
        replaced = True
        break

if not replaced:
    dashes = [i for i, line in enumerate(lines) if line.strip() == "---"]
    if len(dashes) < 2:
        print(f"Erreur : front matter introuvable dans {md_path}", file=sys.stderr)
        sys.exit(1)
    end_fm = dashes[1]
    lines[end_fm + 1:end_fm + 1] = ["", image_line]

with open(md_path, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
PY

echo "Photo ajoutée à $slug : images/$slug.$ext (original local non publié : pdfs/$slug.$ext)"

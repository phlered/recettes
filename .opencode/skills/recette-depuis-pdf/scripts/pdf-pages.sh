#!/usr/bin/env bash
# Convertit un PDF de recette en texte ou en images de pages, dans un dossier temporaire.
# Usage : bash .opencode/skills/recette-depuis-pdf/scripts/pdf-pages.sh "<fichier.pdf>" [dpi]
# Sortie : lignes CLE=VALEUR (TEMP_DIR, INFO:, TEXTE_CARACTERES, MODE, TEXTE, PAGE, HI).
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <fichier.pdf> [dpi]" >&2
  exit 2
fi

pdf="$1"
dpi="${2:-150}"

if [ ! -f "$pdf" ]; then
  echo "ERREUR: fichier introuvable: $pdf" >&2
  exit 1
fi

tmpbase="${TMPDIR:-/tmp}"
tmpbase="${tmpbase%/}"
mkdir -p "$tmpbase/opencode"
tmp="$(mktemp -d "$tmpbase/opencode/recette-pdf.XXXXXXXX")"
echo "TEMP_DIR=$tmp"

if command -v pdfinfo >/dev/null 2>&1; then
  pdfinfo "$pdf" 2>/dev/null | grep -E '^(Title|Pages|Page size):' | sed 's/^/INFO: /' || true
fi

chars=0
if command -v pdftotext >/dev/null 2>&1; then
  pdftotext -layout "$pdf" "$tmp/texte.txt" 2>/dev/null || true
  if [ -f "$tmp/texte.txt" ]; then
    chars="$(tr -d '[:space:]' < "$tmp/texte.txt" | wc -c | tr -d ' ')"
  fi
fi
echo "TEXTE_CARACTERES=$chars"

if [ "${chars:-0}" -ge 80 ]; then
  echo "MODE=texte"
  echo "TEXTE=$tmp/texte.txt"
  exit 0
fi

echo "MODE=images"
if ! command -v pdftoppm >/dev/null 2>&1; then
  echo "ERREUR: pdftoppm introuvable (installer poppler)" >&2
  exit 1
fi

pdftoppm -r "$dpi" -png "$pdf" "$tmp/page"
for f in "$tmp"/page-*.png; do
  [ -e "$f" ] || continue
  dims="?"
  if command -v magick >/dev/null 2>&1; then
    dims="$(magick identify -format '%wx%h' "$f" 2>/dev/null || echo '?')"
  fi
  echo "PAGE=$f ${dims}"
done

# Version 300 dpi prête pour le recadrage de l'illustration (évite un 2e appel pdftoppm).
if [ "${dpi}" -lt 300 ]; then
  pdftoppm -r 300 -png "$pdf" "$tmp/hi"
  for f in "$tmp"/hi-*.png; do
    [ -e "$f" ] || continue
    echo "HI=$f"
  done
else
  for f in "$tmp"/page-*.png; do
    [ -e "$f" ] || continue
    echo "HI=$f"
  done
fi

#!/usr/bin/env bash
# Supprime uniquement un dossier temporaire créé par pdf-pages.sh.
# Usage : bash .opencode/skills/recette-depuis-pdf/scripts/pdf-cleanup.sh "<TEMP_DIR>"
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 <TEMP_DIR>" >&2
  exit 2
fi

dir="$1"
tmpbase="${TMPDIR:-/tmp}"
tmpbase="${tmpbase%/}"

case "$dir" in
  "$tmpbase"/opencode/recette-pdf.*|/tmp/opencode/recette-pdf.*)
    if [ -d "$dir" ]; then
      rm -rf -- "$dir"
      echo "Nettoyé: $dir"
    else
      echo "Déjà absent: $dir"
    fi
    ;;
  *)
    echo "REFUS: '$dir' n'est pas un dossier temporaire recette-pdf.* reconnu" >&2
    exit 1
    ;;
esac

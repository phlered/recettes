#!/usr/bin/env bash
# Publie les recettes, leurs images et leurs thèmes sur main (commit + push).
# Usage : bash .opencode/skills/recette-depuis-pdf/scripts/push-recettes.sh ["message de commit"]

set -euo pipefail

root="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$root"

message="${1:-}"

branch="$(git branch --show-current)"
if [ "$branch" != "main" ]; then
  echo "Erreur : branche courante '$branch' (le site se déploie depuis main). Aucun commit effectué."
  exit 1
fi

git add _recettes images _data/themes.yml

if git diff --cached --quiet -- _recettes images _data/themes.yml; then
  echo "Rien à publier : aucune modification dans _recettes/, images/ ni _data/themes.yml."
  leftover="$(git status --short)"
  if [ -n "$leftover" ]; then
    echo "Fichiers laissés de côté :"
    echo "$leftover"
  fi
  exit 0
fi

if [ -z "$message" ]; then
  titles=()
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    title="$(awk '/^title:/ {sub(/^title:[[:space:]]*/, ""); gsub(/^"|"$/, ""); print; exit}' "$f")"
    if [ -z "$title" ]; then
      title="$(basename "$f" .md | tr '_' ' ')"
    fi
    title="$(printf '%s' "$title" | tr '[:upper:]' '[:lower:]')"
    titles+=("$title")
  done < <(git diff --cached --name-only --diff-filter=A -- _recettes | sort)

  if [ "${#titles[@]}" -eq 1 ]; then
    message="recette ${titles[0]}"
  elif [ "${#titles[@]}" -gt 1 ]; then
    joined=""
    for t in "${titles[@]}"; do
      if [ -z "$joined" ]; then
        joined="$t"
      else
        joined="$joined, $t"
      fi
    done
    message="recettes $joined"
  elif [ -z "$(git diff --cached --name-only -- _recettes _data/themes.yml)" ]; then
    message="modif image"
  else
    message="modif recette"
  fi
fi

git commit -m "$message" -- _recettes images _data/themes.yml
git push origin main

short_hash="$(git rev-parse --short HEAD)"
echo "Publié sur le site : $message ($short_hash). GitHub Pages se met à jour dans 1 à 2 minutes."

leftover="$(git status --short)"
if [ -n "$leftover" ]; then
  echo "Fichiers laissés de côté :"
  echo "$leftover"
fi

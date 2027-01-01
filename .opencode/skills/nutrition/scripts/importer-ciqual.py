#!/usr/bin/env python3
"""Convertit la table officielle Ciqual 2025 (.xlsx) en JSON compact pour le calcul nutritionnel."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from openpyxl import load_workbook

CHAMPS = {
    "kcal": ("Energie, Règlement UE N° 1169 2011 (kcal 100 g)", "Energie, N x facteur Jones, avec fibres (kcal 100 g)"),
    "proteins_g": ("Protéines, N x facteur de Jones (g 100 g)", "Protéines, N x 6.25 (g 100 g)"),
    "carbohydrates_g": ("Glucides (g 100 g)",),
    "sugars_g": ("Sucres (g 100 g)",),
    "fiber_g": ("Fibres alimentaires (g 100 g)",),
    "fat_g": ("Lipides (g 100 g)",),
    "saturated_fat_g": ("AG saturés (g 100 g)",),
    "monounsaturated_fat_g": ("AG monoinsaturés (g 100 g)",),
    "polyunsaturated_fat_g": ("AG polyinsaturés (g 100 g)",),
    "cholesterol_mg": ("Cholestérol (mg 100 g)",),
    "sodium_mg": ("Sodium (mg 100 g)",),
    "salt_g": ("Sel chlorure de sodium (g 100 g)",),
    "potassium_mg": ("Potassium (mg 100 g)",),
}


def normaliser_entete(valeur: object) -> str:
    return " ".join(str(valeur or "").replace("\n", " ").split())


def nombre(valeur: object) -> float | None:
    if valeur is None:
        return None
    if isinstance(valeur, (int, float)) and not isinstance(valeur, bool):
        return float(valeur)
    texte = str(valeur).strip().replace("\u00a0", " ").replace(" ", "")
    if not texte or texte in {"-", "—", "ND", "N/A"}:
        return None
    if texte.lower().startswith("traces"):
        return 0.0
    if texte.startswith(("<", "≤")):
        try:
            return float(texte[1:].replace(",", ".")) / 2
        except ValueError:
            return None
    try:
        return float(texte.replace(",", "."))
    except ValueError:
        return None


def convertir(source: Path, destination: Path) -> None:
    wb = load_workbook(source, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    lignes = ws.iter_rows(values_only=True)
    entetes = [normaliser_entete(v) for v in next(lignes)]
    index = {nom: i for i, nom in enumerate(entetes)}
    positions: dict[str, list[int]] = {
        champ: [index[nom] for nom in noms if nom in index] for champ, noms in CHAMPS.items()
    }
    i_code = index["alim_code"]
    i_nom = index["alim_nom_fr"]
    i_groupe = index.get("alim_grp_nom_fr")
    i_sous_groupe = index.get("alim_ssgrp_nom_fr")
    aliments = []
    for ligne in lignes:
        if not ligne or ligne[i_code] is None:
            continue
        nom = str(ligne[i_nom] or "").strip()
        if not nom:
            continue
        valeurs = {}
        for champ, indices in positions.items():
            valeur = None
            for pos in indices:
                valeur = nombre(ligne[pos])
                if valeur is not None:
                    break
            valeurs[champ] = round(valeur, 3) if valeur is not None else None
        if valeurs.get("sodium_mg") is None and valeurs.get("salt_g") is not None:
            valeurs["sodium_mg"] = round(valeurs["salt_g"] * 400, 1)
        if valeurs.get("salt_g") is None and valeurs.get("sodium_mg") is not None:
            valeurs["salt_g"] = round(valeurs["sodium_mg"] / 400, 2)
        aliments.append(
            {
                "code": str(ligne[i_code]),
                "nom": nom,
                "groupe": str(ligne[i_groupe] or "").strip() if i_groupe is not None else "",
                "sous_groupe": str(ligne[i_sous_groupe] or "").strip() if i_sous_groupe is not None else "",
                **valeurs,
            }
        )
    wb.close()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(
            {
                "source": "Anses. 2025. Table de composition nutritionnelle des aliments Ciqual",
                "version": "Ciqual 2025 (2025-11-03)",
                "licence": "Licence Ouverte Etalab 2.0",
                "base": "100 g",
                "aliments": aliments,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"{len(aliments)} aliments écrits dans {destination}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "destination",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data" / "ciqual.json",
    )
    args = parser.parse_args()
    convertir(args.source, args.destination)


if __name__ == "__main__":
    main()

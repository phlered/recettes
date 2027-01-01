#!/usr/bin/env python3
"""Calcul nutritionnel par portion pour les fiches du site recettes (Ciqual)."""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[4]
DATA = Path(__file__).resolve().parent.parent / "data"
CIQUAL = DATA / "ciqual.json"
ALIAS = DATA / "alias.yml"
RECETTES = RACINE / "_recettes"

CHAMPS = (
    "kcal",
    "proteins_g",
    "carbohydrates_g",
    "sugars_g",
    "fiber_g",
    "fat_g",
    "saturated_fat_g",
    "monounsaturated_fat_g",
    "polyunsaturated_fat_g",
    "cholesterol_mg",
    "sodium_mg",
    "salt_g",
    "potassium_mg",
)

_STOPWORDS = {
    "a", "au", "aux", "avec", "bien", "bio", "de", "des", "d", "du", "en", "et", "la", "le",
    "les", "l", "ou", "pour", "sans", "un", "une", "environ", "env", "type", "gros", "grosse",
    "grosses", "petit", "petite", "petits", "petites", "bon", "bonne", "qualite", "tres",
    "cuit", "cuite", "cuits", "cru", "crue", "crues", "frais", "fraiche", "fraiches", "frais",
}
_UNITES = [
    (r"cuill+[eè]r(?:[eé]e?s?)?\s*(?:a|à)?\s*soupe|c[.\-\s]*(?:a|à)[.\-\s]*(?:soupe|s)|\bcas\b|\bcs\b|tablespoons?|\btbsp\b", "cas"),
    (r"cuill+[eè]r(?:[eé]e?s?)?\s*(?:a|à)?\s*caf[eé]|c[.\-\s]*(?:a|à)[.\-\s]*(?:caf[eé]|c|th[eé])|\bcac\b|\bcc\b|teaspoons?|\btsp\b", "cac"),
    (r"cuill+[eè]r(?:[eé]e?s?)?", "cas"),
    (r"kilogrammes?|kilos?|\bkg\b", "kg"),
    (r"grammes?|\bgr\b|\bg\b", "g"),
    (r"milligrammes?|\bmg\b", "mg"),
    (r"millilitres?|\bml\b", "ml"),
    (r"centilitres?|\bcl\b", "cl"),
    (r"d[eé]cilitres?|\bdl\b", "dl"),
    (r"litres?|\bl\b", "l"),
    (r"pinc[eé]es?", "pincee"),
    (r"gousses?", "gousse"),
    (r"tranches?", "tranche"),
    (r"sachets?", "sachet"),
    (r"paquets?", "paquet"),
    (r"bo[iî]tes?", "boite"),
    (r"briques?", "brique"),
    (r"pots?", "pot"),
    (r"bocaux?|bocal", "bocal"),
    (r"verres?", "verre"),
    (r"tasses?", "tasse"),
    (r"branches?", "branche"),
    (r"filets?", "filet"),
    (r"feuilles?", "feuille"),
    (r"bouquets?", "bouquet"),
    (r"bottes?", "botte"),
    (r"t[êe]tes?", "tete"),
    (r"morceaux?", "morceau"),
    (r"rondelles?", "rondelle"),
    (r"b[âa]tons?", "baton"),
    (r"conserves?", "conserve"),
    (r"gouttes?", "goutte"),
    (r"bouchons?", "bouchon"),
    (r"poign[ée]es?", "poignee"),
    (r"tablettes?", "tablette"),
    (r"cubes?", "cube"),
    (r"tubes?", "tube"),
    (r"brins?", "brin"),
    (r"bols?", "bol"),
    (r"louches?", "louche"),
]
_RE_UNITES = [(re.compile(rf"^(?:{motif})(?![a-zà-ÿ0-9])", re.I), canon) for motif, canon in _UNITES]
_RE_APPROX = re.compile(r"^(?:environ|env\.?|approx\.?|~|≈)\s+", re.I)
_RE_DE = re.compile(r"^(?:de\s+|d['’]\s*|du\s+|des\s+)", re.I)
_FRACTIONS = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": 0.125, "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}
_MOTS_NOMBRES = {
    "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7,
    "huit": 8, "neuf": 9, "dix": 10, "onze": 11, "douze": 12, "demi": 0.5,
}
_POIDS_PIECE = [
    ("oeuf", 50), ("œuf", 50), ("oignon", 100), ("echalote", 30), ("echalotte", 30), ("échalote", 30), ("poire", 180), ("potimarron", 1200), ("palet", 10),
    ("gousse", 3), ("ail", 3), ("carotte", 80), ("pomme de terre", 100), ("pomme", 150),
    ("tomate", 100), ("courgette", 200), ("aubergine", 250), ("poivron", 150),
    ("avocat", 150), ("banane", 100), ("orange", 150), ("citron", 100), ("kiwi", 75),
    ("fraise", 15), ("champignon", 15), ("betterave", 100), ("concombre", 300),
    ("poireau", 150), ("navet", 150), ("patate douce", 200), ("brocoli", 300),
    ("chou-fleur", 500), ("chou rouge", 800), ("chou", 500), ("salade", 150), ("endive", 150),
    ("patate douce", 200), ("panais", 150), ("fenouil", 250), ("topinambour", 150),
    ("pamplemousse", 300), ("melon", 600), ("pasteque", 1500), ("grenade", 250),
    ("radis", 10), ("piment", 15), ("ciboule", 15), ("gingembre", 20), ("carre frais", 30),
    ("gamba", 30), ("noix de saint jacques", 30), ("pruneau", 10), ("cannelloni", 10),
    ("chataigne", 15), ("marron", 15), ("figue", 50), ("olive", 4), ("biscuit cuillere", 8),
    ("biscuit", 10), ("baguette", 250), ("pate feuilletee", 250), ("pate brisee", 250),
    ("pate sablee", 250), ("pate a pizza", 250), ("tablette", 100), ("feuille de brick", 10),
    ("feuille de lasagne", 10), ("bouquet", 30), ("botte", 100), ("brin", 1), ("filet", 150),
    ("pain", 30), ("tranche", 30), ("baguette", 30), ("biscotte", 10), ("galette", 50),
    ("yaourt", 125), ("pot", 125), ("sachet", 5), ("brique", 200), ("boite", 400),
    ("bocal", 400), ("verre", 200), ("tasse", 250), ("paquet", 250), ("filet", 150),
    ("cuisse", 150), ("pilons", 100), ("pilon", 100), ("steak", 125), ("escalope", 120),
    ("tranche de jambon", 40), ("jambon", 40), ("saumon", 150), ("poisson", 150),
]
_POIDS_SPECIAUX = [
    ("levure chimique", None, 11), ("levure pour gateaux", None, 11),
    ("sucre vanille", None, 7.5), ("vanille", "sachet", 7.5),
    ("the", "sachet", 2), ("thé", "sachet", 2), ("infusion", "sachet", 2),
    ("pain de mie", "tranche", 30), ("pain", "tranche", 30),
    ("pate feuilletee", None, 250), ("pate brisee", None, 250), ("pate sablee", None, 250),
    ("pate a pizza", None, 250), ("pate a tarte", None, 250),
    ("bouquet", None, 30), ("botte", None, 100), ("branche", None, 5), ("brin", None, 1),
    ("celeri", "branche", 40), ("branche de celeri", None, 40), ("jaune d'oeuf", None, 20),
    ("feuille", None, 10), ("filet d'huile", "filet", 5), ("filet d'huile", "filet", 5),
    ("bouchon", None, 5), ("goutte", None, 0.05), ("poignee", None, 30),
    ("tasse de farine", "tasse", 120), ("tasse de sucre", "tasse", 200),
    ("tasse d'amande", "tasse", 100), ("tasse de noix de coco", "tasse", 80),
    ("tasse de lait", "tasse", 250), ("tasse d'eau", "tasse", 250),
    ("tasse d'huile", "tasse", 220), ("tasse de riz", "tasse", 200),
    ("cuillere a soupe", None, 15), ("cuillere a cafe", None, 5),
    ("levure", None, 10), ("sucre vanille", "paquet", 7.5),
]
_POIDS_PAR_UNITE = {
    "gousse": 3, "tranche": 30, "sachet": 10, "paquet": 250, "boite": 400, "brique": 200,
    "pot": 125, "bocal": 400, "verre": 200, "tasse": 250, "branche": 5, "brin": 1,
    "filet": 150, "feuille": 10, "bouquet": 30, "botte": 100, "tete": 100, "morceau": 20,
    "rondelle": 5, "baton": 10, "conserve": 400, "tube": 10, "poignee": 30, "pincee": 0.5,
    "goutte": 0.05, "tablette": 100, "cube": 10, "bouchon": 5, "bol": 150, "louche": 100,
}


def normaliser(texte: object) -> str:
    texte = unicodedata.normalize("NFD", str(texte or ""))
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    texte = texte.lower().replace("œ", "oe").replace("'", " ").replace("’", " ")
    return re.sub(r"[^a-z0-9]+", " ", texte).strip()


def tokens(texte: str) -> list[str]:
    resultat = []
    for mot in normaliser(texte).split():
        if len(mot) > 3 and mot.endswith(("s", "x")):
            mot = mot[:-1]
        resultat.append(mot)
    return resultat


def nombre(valeur: str) -> float | None:
    texte = valeur.strip().replace(",", ".")
    if "/" in texte:
        morceaux = texte.split("/")
        if len(morceaux) == 2:
            try:
                return float(morceaux[0]) / float(morceaux[1])
            except (ValueError, ZeroDivisionError):
                return None
    try:
        return float(texte)
    except ValueError:
        return None


def quantite_depuis_texte(valeur: str) -> float | None:
    texte = valeur.strip().lower()
    for symbole, frac in _FRACTIONS.items():
        if symbole in texte:
            prefixe = texte.replace(symbole, "").strip()
            base = 0.0
            if prefixe:
                nombre_prefixe = quantite_depuis_texte(prefixe)
                if nombre_prefixe is None:
                    return None
                base = nombre_prefixe
            return base + frac
    if texte in _MOTS_NOMBRES:
        return float(_MOTS_NOMBRES[texte])
    return nombre(texte)


def _extraire_quantite(texte: str) -> tuple[float | None, bool, str]:
    reste = texte.strip()
    approx = False
    m = _RE_APPROX.match(reste)
    if m:
        approx = True
        reste = reste[m.end():]
    m = re.match(
        r"^(\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?|\d+\s*[½¼¾⅓⅔⅛⅜⅝⅞]|[½¼¾⅓⅔⅛⅜⅝⅞]|1\s*/\s*2|une?|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|demi)\b",
        reste,
        re.I,
    )
    if not m:
        return None, approx, texte
    q1 = quantite_depuis_texte(m.group(1))
    reste2 = reste[m.end():].lstrip()
    m2 = re.match(r"^(?:à|a|ou|to|-|–|—)\s*", reste2, re.I)
    if m2:
        reste3 = reste2[m2.end():]
        m3 = re.match(
            r"^(\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?|\d+\s*[½¼¾⅓⅔⅛⅜⅝⅞]|[½¼¾⅓⅔⅛⅜⅝⅞]|une?|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze)\b",
            reste3,
            re.I,
        )
        if m3 and q1 is not None:
            q2 = quantite_depuis_texte(m3.group(1))
            if q2 is not None:
                q1 = (q1 + q2) / 2
                approx = True
                reste2 = reste3[m3.end():].lstrip()
    return q1, approx, reste2


def _unite_initiale(texte: str) -> tuple[str | None, str]:
    for motif, canonique in _RE_UNITES:
        m = motif.match(texte)
        if m:
            return canonique, texte[m.end():].lstrip(" ,;:-")
    return None, texte


def _poids_piece(nom: str, unite: str | None) -> float | None:
    tokens_nom = tokens(nom)
    for motif, unite_speciale, poids in _POIDS_SPECIAUX:
        if _contient_sequence(tokens_nom, tokens(motif)) and (unite_speciale is None or unite == unite_speciale):
            return float(poids)
    if unite in _POIDS_PAR_UNITE:
        return float(_POIDS_PAR_UNITE[unite])
    for motif, poids in _POIDS_PIECE:
        if _contient_sequence(tokens_nom, tokens(motif)):
            return float(poids)
    return None


def _nettoyer_nom(brut: str) -> str:
    texte = re.sub(r"\([^)]*\)", " ", brut).strip()
    texte = texte.split(",")[0].strip()
    texte = re.sub(r"^(?:ou\s+plus\s+de|environ|env\.?)\s+", "", texte, flags=re.I)
    texte = re.split(r"\s+ou\s+", texte, maxsplit=1, flags=re.I)[0]
    texte = _RE_DE.sub("", texte.strip())
    texte = re.sub(r"\s+(?:bien\s+)?(?:mûr[e]?|coup[ée]e?s?|éminc[ée]e?s?|hach[ée]e?s?|râp[ée]e?s?|fondu[e]?s?|cisel[ée]e?s?|effiloch[ée]e?s?|lav[ée]e?s?|pel[ée]e?s?|épépin[ée]e?s?|égoutt[ée]e?s?|détaill[ée]e?s?|ramolli[e]?s?|tamisé[e]?s?)\b.*$", "", texte, flags=re.I)
    texte = re.sub(r"\b(?:facultatif|facultative|optionnel|optionnelle)\b", "", texte, flags=re.I)
    return re.sub(r"\s+", " ", texte).strip(" ,;:-")


def parser_ingredient(brut: str) -> dict:
    texte = str(brut or "").replace("\u00a0", " ").replace("’", "'").strip()
    optionnel = bool(re.search(r"\(\s*(?:facultatif|facultative|optionnel|optionnelle)[^)]*\)|\b(?:facultatif|facultative|optionnel|optionnelle)\b", texte, re.I))
    texte = re.sub(r"\([^)]*(?:facultatif|facultative|optionnel|optionnelle)[^)]*\)", "", texte, flags=re.I)
    texte = re.sub(r"\b(?:facultatif|facultative|optionnel|optionnelle)\b", "", texte, flags=re.I)
    if re.match(r"^(?:pour\b|ingr[eé]dients?\b)", texte.strip(), re.I):
        return {"brut": brut, "ignore": True}
    m_peu = re.match(r"^un\s+peu\s+(?:de\s+|d['’]\s*)", texte, re.I)
    if m_peu:
        qte, approx, reste = 5.0, True, texte[m_peu.end():]
        unite, reste = "g", reste
    else:
        qte, approx, reste = _extraire_quantite(texte)
        unite = None
    if qte is None and re.match(r"^(?:pinc[eé]e|cuill+[eè]r|gousse|tranche|filet|branche|feuille|bouquet|botte|brin|tasse|verre|bo[iî]te|sachet|paquet|pot|bol|louche)\b", texte, re.I):
        qte = 1.0
        reste = texte
    if qte is not None:
        m_taille = re.match(r"^(?:petite?|gros(?:se)?|grande?|demi[\s-]+)\s*", reste, re.I)
        if m_taille:
            if m_taille.group(0).lower().startswith("demi"):
                qte = qte / 2 if qte else qte
            reste = reste[m_taille.end():]
    if not m_peu:
        unite, reste = _unite_initiale(reste) if qte is not None else (None, texte)
    nom = _nettoyer_nom(reste)
    # Poids net explicite dans le nom, ex. « pot de yaourt ... de 125 g »
    poids_explicite = None
    m = re.search(r"\bde\s+(\d+(?:[.,]\d+)?)\s*(kg|g|gr|cl|ml|l)\b", nom, re.I)
    if m:
        valeur = float(m.group(1).replace(",", "."))
        u = m.group(2).lower()
        poids_explicite = valeur * (1000 if u == "kg" else 10 if u == "cl" else 1000 if u == "l" else 1)
        nom = re.sub(r"\bde\s+\d+(?:[.,]\d+)?\s*(?:kg|g|gr|cl|ml|l)\b", "", nom, flags=re.I).strip()
    grammes = None
    probleme = None
    if qte is not None:
        if unite in {"g", None}:
            if unite == "g":
                grammes = qte
            else:
                poids = _poids_piece(nom, None)
                if poids is not None:
                    grammes = qte * poids
                else:
                    probleme = "unité ou poids par pièce inconnu"
        elif unite == "kg":
            grammes = qte * 1000
        elif unite == "mg":
            grammes = qte / 1000
        elif unite in {"ml", "cl", "dl", "l"}:
            facteur = {"ml": 1, "cl": 10, "dl": 100, "l": 1000}[unite]
            grammes = qte * facteur
        elif unite in {"cas", "cac"}:
            grammes = qte * (15 if unite == "cas" else 5)
        elif unite == "pincee":
            grammes = qte * 0.5
        else:
            poids = _poids_piece(nom, unite)
            if poids is None:
                probleme = f"poids par {unite} inconnu"
            else:
                grammes = qte * poids
        if poids_explicite is not None and grammes is not None:
            grammes = poids_explicite
        elif poids_explicite is not None and grammes is None:
            grammes = poids_explicite
            probleme = None
    else:
        probleme = "quantité absente"
    return {
        "brut": str(brut),
        "nom": nom,
        "quantite": qte,
        "unite": unite,
        "grammes": grammes,
        "approximatif": approx,
        "optionnel": optionnel,
        "probleme": probleme,
        "ignore": False,
    }


def _front_matter(texte: str) -> tuple[str, str]:
    if not texte.startswith("---"):
        return "", texte
    fin = texte.find("\n---", 3)
    if fin < 0:
        return "", texte
    return texte[3:fin], texte[fin + 4:]


def _lire_meta(texte: str) -> dict:
    front, _ = _front_matter(texte)
    try:
        donnees = yaml.safe_load(front) or {}
        return donnees if isinstance(donnees, dict) else {}
    except yaml.YAMLError:
        return {}


def _est_titre_ingredients(titre: str) -> bool:
    t = re.sub(r"[^\w\s'’]", " ", titre).strip().lower()
    if re.search(r"\bingr[ée]dients?\b", t):
        return True
    return bool(re.match(r"^pour\s+(?:la|le|les|l['’]|un|une|des|du)\b", t))


def _ligne_ingredient_vers_texte(ligne: str) -> str:
    # Format « Farine T65 : **25 g** » -> « 25 g Farine T65 »
    m = re.match(r"^(.+?)\s*:\s*\*\*(.+?)\*\*\s*$", ligne)
    if m:
        nom = m.group(1).strip()
        quantite = m.group(2).strip()
        return f"{quantite} {nom}"
    # Retire le gras Markdown autour des quantités restantes
    return re.sub(r"\*\*", "", ligne).strip()


def _section_non_ingredients(titre: str) -> bool:
    t = normaliser(titre)
    return bool(re.search(
        r"\b(?:preparation|instructions?|methode|etapes?|cuisson|realisation|astuces?|conseils?|resultat|notes?|materiel|ustensiles?|montage|dressage|service|conservation|variantes?|suggestions?|accompagnement)\b",
        t,
    ))


def _nettoyer_ligne_ingredient(ligne: str) -> str | None:
    brut = ligne.rstrip()
    if not brut.strip():
        return None
    if brut.lstrip().startswith("#") or brut.strip() in {"---", "***", "___"}:
        return None
    etait_liste = bool(re.match(r"^\s*(?:[-*+•]|\t|\d+[.)]\s)", brut))
    segments = [s.strip() for s in brut.split("\t") if s.strip()]
    texte = segments[-1] if segments else brut.strip()
    texte = re.sub(r"^[^\w\d(\[]+", "", texte).strip()
    if not texte or texte.startswith("#"):
        return None
    if re.match(r"^(?:pour\b|ingr[eé]dients?\b|ou\s)", texte, re.I):
        return None
    if not (etait_liste or re.match(r"^\d", texte) or re.match(r"^(?:un|une|des|du|de\s+la|de\s+l['’]|quelques|pinc[eé]e|environ)\b", texte, re.I)):
        return None
    if len(texte) > 130 or re.search(r"\b(?:recette|glaçage|quantités ci-dessous|ne comporte pas)\b", texte, re.I):
        return None
    return _ligne_ingredient_vers_texte(texte)


def extraire_ingredients(texte: str) -> list[str]:
    meta = _lire_meta(texte)
    ingredients = meta.get("ingredients")
    if isinstance(ingredients, list) and ingredients:
        propres = []
        for i in ingredients:
            texte_i = str(i).strip()
            if not texte_i:
                continue
            if len(texte_i) > 130 or re.search(r"\b(?:recette|glaçage|quantités ci-dessous|ne comporte pas)\b", texte_i, re.I):
                continue
            propres.append(texte_i)
        return propres
    # Sections Markdown avant la préparation : « Ingrédients », « Pour la pâte », « Pâte », « Crème »...
    morceaux = re.split(r"(?m)^(##\s+.*)$", texte)
    lignes = []
    for i in range(1, len(morceaux), 2):
        titre = morceaux[i].lstrip("#").strip()
        corps = morceaux[i + 1] if i + 1 < len(morceaux) else ""
        if _section_non_ingredients(titre):
            break
        if not re.match(r"^[-*+]\s+", corps.strip()) and "\t" not in corps and not _est_titre_ingredients(titre):
            # Section manifestement rédigée en prose sans liste d'ingrédients
            if not re.search(r"\b\d+\s*(?:g|kg|ml|cl|l)\b", corps, re.I):
                continue
        for brut in corps.splitlines():
            contenu = _nettoyer_ligne_ingredient(brut)
            if contenu:
                lignes.append(contenu)
    return lignes

def extraire_servings(texte: str) -> int | None:
    meta = _lire_meta(texte)
    if meta.get("servings"):
        try:
            return int(meta["servings"])
        except (TypeError, ValueError):
            pass
    for motif in (
        r"pour\s+(\d+)\s+personnes?",
        r"ingr[ée]dients?\s*\((\d+)\s*personnes?\)",
        r"(\d+)\s+personnes?",
    ):
        m = re.search(motif, texte, re.I)
        if m:
            return int(m.group(1))
    return None


def charger_ciqual() -> list[dict]:
    return json.loads(CIQUAL.read_text(encoding="utf-8"))["aliments"]


def charger_alias() -> dict[str, str]:
    if not ALIAS.is_file():
        return {}
    try:
        donnees = yaml.safe_load(ALIAS.read_text(encoding="utf-8")) or {}
        return {str(k): str(v) for k, v in donnees.items()}
    except yaml.YAMLError:
        return {}


def _score_match(nom: str, nom_ciqual: str) -> float:
    a = [t for t in tokens(nom) if t not in _STOPWORDS]
    b = [t for t in tokens(nom_ciqual) if t not in _STOPWORDS]
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    sa = " ".join(a)
    sb = " ".join(b)
    if sb == sa or sb.startswith(sa + " ") or sa.startswith(sb + " "):
        return 0.93
    communs = 0
    for mot in a:
        if any(mot == autre or (len(mot) >= 3 and (autre.startswith(mot) or mot.startswith(autre))) for autre in b):
            communs += 1
    score = 0.75 * (communs / len(a)) + 0.25 * (communs / len(b))
    if sa in sb:
        score += 0.12
    return min(1.0, score)


def _contient_sequence(tokens_nom: list[str], tokens_cle: list[str]) -> bool:
    if not tokens_cle or len(tokens_cle) > len(tokens_nom):
        return False
    return any(
        tokens_nom[i : i + len(tokens_cle)] == tokens_cle
        for i in range(len(tokens_nom) - len(tokens_cle) + 1)
    )


def trouver_aliment(ingredient: str, aliments: list[dict], index_nom: dict[str, dict], alias: dict[str, str]) -> tuple[dict | None, float, str]:
    nom = ingredient["nom"]
    tokens_nom = [t for t in tokens(nom) if t not in _STOPWORDS]
    # 1. alias (le plus spécifique d'abord)
    for cle, code in sorted(
        alias.items(),
        key=lambda paire: (len([t for t in tokens(paire[0]) if t not in _STOPWORDS]), len(paire[0])),
        reverse=True,
    ):
        tokens_cle = [t for t in tokens(cle) if t not in _STOPWORDS]
        if _contient_sequence(tokens_nom, tokens_cle):
            if code == "__IGNORE__":
                return None, 0.0, "ignore"
            aliment = index_nom.get(code)
            if aliment:
                return aliment, 1.0, "alias"
    # 2. correspondance automatique
    meilleur = None
    meilleur_score = 0.0
    for aliment in aliments:
        score = _score_match(nom, aliment["nom"])
        if score > meilleur_score:
            meilleur = aliment
            meilleur_score = score
    if meilleur is not None and meilleur_score >= 0.78:
        return meilleur, meilleur_score, "auto"
    return None, meilleur_score, "aucun"


def calculer(texte: str, arg_aliments: list[dict], index_nom: dict[str, dict], alias: dict[str, str], forcer_auto: bool = False) -> dict:
    servings = extraire_servings(texte)
    servings_estime = servings is None
    if servings_estime:
        meta = _lire_meta(texte)
        tags = " ".join(str(t) for t in (meta.get("tags") or [])).lower()
        titre = str(meta.get("title") or "").lower()
        texte_repere = f"{tags} {titre}"
        dessert = any(
            mot in texte_repere
            for mot in (
                "sucré", "sucre", "dessert", "gâteau", "gateau", "brownie", "cookie", "biscuit",
                "pâtisserie", "patisserie", "tarte", "clafoutis", "brioche", "broyé", "broye",
                "galette des rois", "financier", "madeleine", "gaufre", "kouign", "basboussa",
                "visitandine", "mendiant", "truffe", "far breton", "far_breton", "pain d'épice",
                "pain d'epice", "rice crispies", "pâte brisée", "pate brisee", "pâte sablée",
            )
        ) and not any(mot in tags for mot in ("salé", "salee", "salée", "plat principal", "apéritif", "entrée"))
        if dessert or "pain" in tags or "boulangerie" in tags:
            servings = 8
        else:
            servings = 4
    bruts = extraire_ingredients(texte)
    totaux = {champ: 0.0 for champ in CHAMPS}
    details = []
    non_reconnus = []
    quantites_manquantes = []
    incertains = []
    for brut in bruts:
        ing = parser_ingredient(brut)
        if ing.get("ignore"):
            continue
        if ing["optionnel"]:
            incertains.append(brut)
        if ing["quantite"] is None:
            quantites_manquantes.append(brut)
            details.append({**ing, "aliment": None, "score": 0.0, "statut": "quantité absente"})
            continue
        if ing["grammes"] is None:
            non_reconnus.append(f"{brut} — {ing['probleme']}")
            details.append({**ing, "aliment": None, "score": 0.0, "statut": ing["probleme"] or "unité inconnue"})
            continue
        aliment, score, methode = trouver_aliment(ing, arg_aliments, index_nom, alias)
        if aliment is None and methode == "ignore":
            details.append({**ing, "aliment": None, "score": 0.0, "methode": methode, "statut": "ignoré"})
            continue
        if aliment is None:
            non_reconnus.append(brut)
            details.append({**ing, "aliment": None, "score": round(score, 2), "statut": "aliment non reconnu"})
            continue
        if score < 0.7:
            incertains.append(f"{brut} → {aliment['nom']} ({score:.2f})")
        facteur = ing["grammes"] / 100.0
        for champ in CHAMPS:
            valeur = aliment.get(champ)
            if valeur is not None:
                totaux[champ] += float(valeur) * facteur
        details.append({**ing, "aliment": aliment["nom"], "code": aliment["code"], "score": round(score, 2), "methode": methode, "statut": "ok"})
    portion = {}
    for champ in CHAMPS:
        valeur = totaux[champ] / servings
        if champ == "kcal":
            portion[champ] = int(round(valeur))
        elif champ in {"sodium_mg", "potassium_mg", "cholesterol_mg"}:
            portion[champ] = int(round(valeur))
        elif champ == "salt_g":
            portion[champ] = round(valeur, 2)
        else:
            portion[champ] = round(valeur, 1)
    confiance = "haute"
    if quantites_manquantes or incertains:
        confiance = "moyenne"
    if non_reconnus:
        confiance = "faible"
    return {
        "nutrition": {
            "version": 1,
            "base": "portion",
            "servings": servings,
            **({"servings_estimated": True} if servings_estime else {}),
            **portion,
            "source": "Ciqual 2025 (ANSES)",
            "confidence": confiance,
            "missing_ingredients": [x.split(" — ")[0] for x in non_reconnus] + quantites_manquantes,
            "uncertain_ingredients": incertains,
            "calculated_at": __import__("datetime").date.today().isoformat(),
        },
        "details": details,
        "non_reconnus": non_reconnus,
        "quantites_manquantes": quantites_manquantes,
        "incertains": incertains,
        "servings": servings,
    }


def _yaml_scalaire(valeur: object) -> str:
    if isinstance(valeur, bool):
        return "true" if valeur else "false"
    if isinstance(valeur, (int, float)):
        return str(valeur)
    return json.dumps(str(valeur), ensure_ascii=False)


def bloc_nutrition_yaml(nutrition: dict) -> str:
    lignes = ["nutrition:"]
    for cle, valeur in nutrition.items():
        if isinstance(valeur, list):
            if not valeur:
                lignes.append(f"  {cle}: []")
            else:
                lignes.append(f"  {cle}:")
                for element in valeur:
                    lignes.append(f"    - {_yaml_scalaire(element)}")
        else:
            lignes.append(f"  {cle}: {_yaml_scalaire(valeur)}")
    return "\n".join(lignes)


def remplacer_nutrition(texte: str, nutrition: dict) -> str:
    if not texte.startswith("---"):
        raise ValueError("bloc front matter absent")
    fin = texte.find("\n---", 3)
    if fin < 0:
        raise ValueError("bloc front matter non fermé")
    front = texte[3:fin]
    reste = texte[fin + 4:]
    lignes = front.splitlines()
    nouvelles = []
    ignorer = False
    for ligne in lignes:
        if re.match(r"^nutrition\s*:", ligne):
            ignorer = True
            continue
        if ignorer:
            if ligne.startswith((" ", "\t")):
                continue
            ignorer = False
        nouvelles.append(ligne)
    front_nouveau = "\n".join(lignes[:0]) if False else "\n".join(nouvelles)
    bloc = "\n" + bloc_nutrition_yaml(nutrition)
    return "---" + front_nouveau + bloc + "\n---" + reste


def traiter_recette(chemin: Path, arg_aliments: list[dict], index_nom: dict[str, dict], alias: dict[str, str], ecrire: bool = True) -> dict:
    texte = chemin.read_text(encoding="utf-8-sig")
    resultat = calculer(texte, arg_aliments, index_nom, alias)
    if ecrire:
        nouveau = remplacer_nutrition(texte, resultat["nutrition"])
        chemin.write_text(nouveau, encoding="utf-8")
    return resultat


def main() -> int:
    parser = argparse.ArgumentParser(description="Calcul nutritionnel Ciqual par portion des recettes.")
    parser.add_argument("slugs", nargs="*", help="Slugs de recettes ; vide avec --toutes ou --manquantes.")
    parser.add_argument("--toutes", action="store_true")
    parser.add_argument("--manquantes", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    aliments = charger_ciqual()
    index_nom = {aliment["code"]: aliment for aliment in aliments}
    index_par_code = index_nom
    alias = charger_alias()
    if args.toutes or args.manquantes or not args.slugs:
        if args.manquantes:
            chemins = []
            for chemin in sorted(RECETTES.glob("*.md")):
                meta = _lire_meta(chemin.read_text(encoding="utf-8-sig"))
                if not isinstance(meta.get("nutrition"), dict):
                    chemins.append(chemin)
        else:
            chemins = sorted(RECETTES.glob("*.md"))
    else:
        chemins = [RECETTES / f"{slug}.md" for slug in args.slugs]
    total = 0
    alertes = 0
    for chemin in chemins:
        if not chemin.is_file():
            print(f"[introuvable] {chemin.name}", file=sys.stderr)
            continue
        try:
            resultat = traiter_recette(chemin, aliments, index_par_code, alias, ecrire=not args.dry_run)
        except Exception as exc:  # noqa: BLE001
            print(f"[ERREUR] {chemin.stem}: {exc}", file=sys.stderr)
            continue
        total += 1
        n = resultat["nutrition"]
        print(f"{chemin.stem}: {n['kcal']} kcal/portion · P {n['proteins_g']} g · G {n['carbohydrates_g']} g · L {n['fat_g']} g · {n['confidence']}")
        if resultat["non_reconnus"]:
            alertes += 1
            print("  non reconnus: " + " | ".join(resultat["non_reconnus"]))
        if resultat["quantites_manquantes"]:
            alertes += 1
            print("  quantités manquantes: " + " | ".join(resultat["quantites_manquantes"]))
        if args.verbose:
            for detail in resultat["details"]:
                if detail.get("statut") != "ok":
                    print("   ", detail)
    print(f"\n{total} recettes traitées, {alertes} avec alertes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

import yaml

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "nutrition.py"
spec = importlib.util.spec_from_file_location("nutrition_script", MODULE_PATH)
nutrition = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nutrition)

CHAMPS = nutrition.CHAMPS


def portion(**valeurs):
    base = {champ: 0.0 for champ in CHAMPS}
    base.update(valeurs)
    return base


def groupes_vides():
    return {groupe: 0.0 for groupe in nutrition.GROUPES_SORTIE}


class TestReperes(unittest.TestCase):
    def setUp(self):
        self.aliments = nutrition.charger_ciqual()
        self.index = {str(a["code"]): a for a in self.aliments}
        self.alias = nutrition.charger_alias()

    def test_interpolation_et_borne(self):
        self.assertEqual(nutrition._interpoler(0, [(0, 100), (10, 0)]), 100)
        self.assertEqual(nutrition._interpoler(5, [(0, 100), (10, 0)]), 50)
        self.assertEqual(nutrition._interpoler(20, [(0, 100), (10, 0)]), 0)
        self.assertEqual(nutrition._borne(130), 100)
        self.assertEqual(nutrition._borne(-5), 0)

    def test_carre_de_beurre_contre_plat_complet(self):
        beurre = portion(
            kcal=75, proteins_g=0.1, carbohydrates_g=0.1, sugars_g=0.1, fiber_g=0.0,
            fat_g=82.0, saturated_fat_g=52.0, monounsaturated_fat_g=21.0,
            polyunsaturated_fat_g=2.0, cholesterol_mg=215, sodium_mg=10, salt_g=0.02,
            potassium_mg=24, added_sugars_g=0.0,
        )
        plat = portion(
            kcal=520, proteins_g=28.0, carbohydrates_g=48.0, sugars_g=6.0, fiber_g=9.0,
            fat_g=22.0, saturated_fat_g=9.0, monounsaturated_fat_g=8.0,
            polyunsaturated_fat_g=3.0, cholesterol_mg=70, sodium_mg=600, salt_g=1.5,
            potassium_mg=1000, added_sugars_g=2.0,
        )
        beurre_g = groupes_vides()
        plat_g = groupes_vides()
        plat_g.update({"legumes": 180, "legumes_secs": 80, "cereales_completes": 100, "matieres_grosses_vegetales": 15})
        reperes_beurre, _ = nutrition.calculer_reperes(beurre, beurre_g, 10, 1, 0, "plat")
        reperes_plat, _ = nutrition.calculer_reperes(plat, plat_g, 400, 1, 180 + 60 + 30, "plat")
        self.assertEqual(set(reperes_beurre), {"coeur", "glycemie", "poids_satiete"})
        self.assertNotIn("global", reperes_beurre)
        self.assertLess(reperes_beurre["coeur"], 40)
        self.assertLess(reperes_beurre["poids_satiete"], 20)
        self.assertGreater(reperes_plat["coeur"], reperes_beurre["coeur"])
        self.assertGreater(reperes_plat["poids_satiete"], reperes_beurre["poids_satiete"])
        self.assertGreater(reperes_plat["poids_satiete"], 70)

    def test_portion_tres_petite_penalisee(self):
        portion_nut = portion(
            kcal=75, proteins_g=0.1, carbohydrates_g=0.1, sugars_g=0.1, fiber_g=0.0,
            fat_g=82.0, saturated_fat_g=52.0, monounsaturated_fat_g=21.0,
            polyunsaturated_fat_g=2.0, cholesterol_mg=215, sodium_mg=10, salt_g=0.02,
            potassium_mg=24, added_sugars_g=0.0,
        )
        petit, _ = nutrition.calculer_reperes(portion_nut, groupes_vides(), 10, 1, 0, "dessert")
        normal, _ = nutrition.calculer_reperes(portion_nut, groupes_vides(), 125, 1, 0, "dessert")
        self.assertLess(petit["poids_satiete"], normal["poids_satiete"])

    def test_aucun_repere_sans_quantite(self):
        texte = """---\nlayout: default\ntitle: Vague\ndate: \"2027-01-01\"\ntags: [plat]\n---\n\n# Vague\n\n## Ingrédients\n\n- Des légumes\n- Du sel\n"""
        resultat = nutrition.calculer(texte, self.aliments, self.index, self.alias, slug="vague")
        self.assertIsNone(resultat["nutrition"]["reperes"])
        self.assertIsNone(resultat["nutrition"]["portion_g"])
        self.assertTrue(resultat["nutrition"]["reperes_estimes"])

    def test_sucres_ajoutes_et_groupes(self):
        texte = """---\nlayout: default\ntitle: Test sucre\ndate: \"2027-01-01\"\ntags: [dessert]\nservings: 2\n---\n\n# Test sucre\n\n## Ingrédients\n\n- 100 g de sucre\n- 250 g de tomates\n"""
        resultat = nutrition.calculer(texte, self.aliments, self.index, self.alias, slug="test_sucre")
        nut = resultat["nutrition"]
        self.assertAlmostEqual(nut["portion_g"], 175.0, places=1)
        self.assertAlmostEqual(nut["added_sugars_g"], 50.0, delta=0.2)
        self.assertGreater(nut["groupes"]["legumes_g"], 0)
        self.assertGreater(nut["groupes"]["sucres_ajoutes_g"], 0)
        self.assertTrue(nut["added_sugars_estime"])
        self.assertIsNotNone(nut["reperes"])
        self.assertLess(nut["reperes"]["glycemie"], 80)

    def test_classification_groupes(self):
        groupes = nutrition.charger_groupes()
        legume = {"code": "x", "nom": "Tomate, crue"}
        self.assertEqual(nutrition.classer_groupe("tomates", legume, groupes), "legumes")
        fruit = {"code": "y", "nom": "Pomme, chair et peau, crue"}
        self.assertEqual(nutrition.classer_groupe("pomme", fruit, groupes), "fruits")
        pomme_de_terre = {"code": "z", "nom": "Pomme de terre, cuite"}
        self.assertEqual(nutrition.classer_groupe("pommes de terre", pomme_de_terre, groupes), None)
        sucre = {"code": "s", "nom": "Sucre blanc"}
        self.assertTrue(nutrition.est_sucre_ajoute("sucre", sucre, groupes))
        self.assertEqual(nutrition.classer_groupe("sucre", sucre, groupes), "sucres_ajoutes")
        saumon = {"code": "p", "nom": "Saumon, cuit"}
        self.assertEqual(nutrition.classer_groupe("saumon", saumon, groupes), "poissons_gras")

    def test_serialisation_yaml_nidifiee(self):
        nutrition_dict = {
            "version": 2,
            "kcal": 257,
            "portion_g": 350.4,
            "portion_g_estime": True,
            "reperes": {"coeur": 80, "glycemie": 100, "poids_satiete": 94},
            "reperes_detail": {"coeur": {"ags_pct_energie": 8.3, "sel_g": 1.07}},
            "groupes": {"legumes_g": 1139.0, "fruits_g": 0.0},
            "missing_ingredients": ["sel", "poivre"],
        }
        texte = nutrition.bloc_nutrition_yaml(nutrition_dict)
        donnees = yaml.safe_load(texte)
        self.assertEqual(donnees["nutrition"]["portion_g"], 350.4)
        self.assertEqual(donnees["nutrition"]["reperes"]["coeur"], 80)
        self.assertEqual(donnees["nutrition"]["groupes"]["legumes_g"], 1139.0)
        self.assertEqual(donnees["nutrition"]["missing_ingredients"], ["sel", "poivre"])


if __name__ == "__main__":
    unittest.main()

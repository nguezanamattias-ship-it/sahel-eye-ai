"""
Tests du moteur de fusion — vérifient les 4 niveaux de sortie et la cohérence.
"""

import numpy as np
import importlib.util
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_niveaux_constant():
    path = os.path.join(PROJECT_ROOT, "src", "fusion", "moteur_decision.py")
    module = load_module("moteur_decision", path)

    assert module.NIVEAU_INFO == "Information"
    assert module.NIVEAU_VIGILANCE == "Vigilance"
    assert module.NIVEAU_RISQUE == "Risque élevé estimé"
    assert module.NIVEAU_INSUFFISANT == "Données insuffisantes"


def test_fusion_returns_insufficient_when_no_data():
    path = os.path.join(PROJECT_ROOT, "src", "fusion", "moteur_decision.py")
    module = load_module("moteur_decision", path)

    eval_flood = {"niveau": module.NIVEAU_INSUFFISANT, "facteurs": [], "confiance": "faible"}
    eval_drought = {"niveau": module.NIVEAU_INSUFFISANT, "facteurs": [], "confiance": "faible"}

    result = module.fusion(eval_flood, eval_drought)
    assert result == module.NIVEAU_INSUFFISANT


def test_fusion_vigilance_priority():
    path = os.path.join(PROJECT_ROOT, "src", "fusion", "moteur_decision.py")
    module = load_module("moteur_decision", path)

    eval_flood = {"niveau": module.NIVEAU_VIGILANCE, "facteurs": [], "confiance": "moyenne"}
    eval_drought = {"niveau": module.NIVEAU_INFO, "facteurs": [], "confiance": "moyenne"}

    result = module.fusion(eval_flood, eval_drought)
    assert result == module.NIVEAU_VIGILANCE


def test_fusion_risque_priority():
    path = os.path.join(PROJECT_ROOT, "src", "fusion", "moteur_decision.py")
    module = load_module("moteur_decision", path)

    eval_flood = {"niveau": module.NIVEAU_RISQUE, "facteurs": [], "confiance": "moyenne"}
    eval_drought = {"niveau": module.NIVEAU_VIGILANCE, "facteurs": [], "confiance": "moyenne"}

    result = module.fusion(eval_flood, eval_drought)
    assert result == module.NIVEAU_RISQUE


def test_generate_fiche_contains_7_elements():
    path = os.path.join(PROJECT_ROOT, "src", "fusion", "moteur_decision.py")
    module = load_module("moteur_decision", path)

    eval_flood = {"niveau": module.NIVEAU_VIGILANCE, "facteurs": ["facteur flood"], "confiance": "moyenne"}
    eval_drought = {"niveau": module.NIVEAU_INFO, "facteurs": ["facteur drought"], "confiance": "moyenne"}

    fiche = module.generate_fiche(module.NIVEAU_VIGILANCE, eval_flood, eval_drought)

    # Les 7 éléments obligatoires
    assert "FACTEURS OBSERVÉS" in fiche
    assert "DONNÉES MANQUANTES" in fiche
    assert "PÉRIODE ANALYSÉE" in fiche
    assert "ÉCHELLE SPATIALE" in fiche
    assert "NIVEAU DE CONFIANCE" in fiche
    assert "LIMITES CONNUES" in fiche
    assert "ACTION DE VÉRIFICATION" in fiche
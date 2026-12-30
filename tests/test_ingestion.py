"""
Tests d'ingestion — vérifient que les scripts existent et sont importables.
Les tests ne téléchargent pas de données (trop long) : ils vérifient la structure.
"""

import os
import importlib.util

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_sentinel2_script_exists():
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "sentinel2.py")
    assert os.path.isfile(path), f"Script manquant : {path}"


def test_sentinel1_script_exists():
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "sentinel1.py")
    assert os.path.isfile(path), f"Script manquant : {path}"


def test_chirps_script_exists():
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "chirps.py")
    assert os.path.isfile(path), f"Script manquant : {path}"


def test_sentinel2_importable():
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "sentinel2.py")
    spec = importlib.util.spec_from_file_location("sentinel2", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert hasattr(module, "find_scene")
    assert hasattr(module, "compute_ndvi")
    assert hasattr(module, "save_ndvi")


def test_sentinel1_importable():
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "sentinel1.py")
    spec = importlib.util.spec_from_file_location("sentinel1", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert hasattr(module, "find_scene")
    assert hasattr(module, "detect_water")
    assert hasattr(module, "save_water")
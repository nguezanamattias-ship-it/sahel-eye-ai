"""
Tests des indicateurs — vérifient les calculs de NDVI et de SPI simplifié.
"""

import numpy as np
import pytest
import importlib.util
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ndvi_formula():
    """NDVI = (NIR - RED) / (NIR + RED)"""
    nir = np.array([0.8, 0.6, 0.4], dtype="float32")
    red = np.array([0.2, 0.4, 0.4], dtype="float32")
    ndvi = (nir - red) / (nir + red)
    assert pytest.approx(ndvi[0]) == 0.6
    assert pytest.approx(ndvi[1]) == 0.2
    assert pytest.approx(ndvi[2]) == 0.0


def test_ndvi_range():
    """Le NDVI doit rester dans [-1, 1] pour des réflectances positives."""
    nir = np.array([0.9, 0.5, 0.1], dtype="float32")
    red = np.array([0.1, 0.5, 0.9], dtype="float32")
    ndvi = (nir - red) / (nir + red)
    assert np.all(ndvi >= -1.0) and np.all(ndvi <= 1.0)


def test_spi_returns_none_under_6_months():
    """Le SPI doit refuser d'être calculé sur moins de 6 mois."""
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "chirps.py")
    module = load_module("chirps", path)

    # 5 mois < 6 → doit retourner None
    result = module.compute_spi_3m([0.0, 0.02, 0.0, 9.89, 32.61])
    assert result is None


def test_spi_computes_with_6_months():
    """Le SPI doit être calculable avec 6 mois de données."""
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "chirps.py")
    module = load_module("chirps", path)

    # 6 mois → doit retourner un float
    result = module.compute_spi_3m([0.0, 0.02, 0.0, 9.89, 32.61, 50.0])
    assert result is not None
    assert isinstance(result, float)


def test_spi_returns_none_on_constant_data():
    """Le SPI ne peut pas être calculé si toutes les valeurs sont identiques."""
    path = os.path.join(PROJECT_ROOT, "src", "ingestion", "chirps.py")
    module = load_module("chirps", path)

    result = module.compute_spi_3m([10.0, 10.0, 10.0, 10.0, 10.0, 10.0])
    assert result is None
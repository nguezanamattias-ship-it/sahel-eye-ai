"""
SAHEL EYE AI — Modèle FLOOD AI : Random Forest
Entraîne un classifieur Random Forest pour distinguer eau/non-eau à partir
des bandes radar VV et VH.

⚠️ IMPORTANT — HONNÊTETÉ SCIENTIFIQUE :
Les labels utilisés sont des PSEUDO-LABELS issus du seuillage VV (-17 dB).
Ce ne sont PAS des observations terrain validées. Le modèle reproduit donc
le seuillage avec des frontières plus lisses — ce qui est utile pour tester
le pipeline ML, mais ne remplace pas une vérité terrain.
"""

import os
import glob
import numpy as np
import rasterio
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    precision_score, recall_score, f1_score, confusion_matrix, classification_report
)
import planetary_computer
from pystac_client import Client

BBOX = [13.20, 9.10, 13.60, 9.50]
COLLECTION = "sentinel-1-rtc"
STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
DATE_RANGE = "2024-01-01/2026-12-31"

DOWNSAMPLE = 20  # plus agressif pour l'entraînement
VV_THRESHOLD_DB = -17.0
N_SAMPLES = 100_000
RANDOM_STATE = 42

OUTPUT_DIR = "data/outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def find_scenes(limit=2):
    """Récupère les 2 scènes les plus récentes pour faire un split temporel."""
    catalog = Client.open(STAC_URL)
    search = catalog.search(
        collections=[COLLECTION],
        bbox=BBOX,
        datetime=DATE_RANGE,
        limit=10,
    )
    items = list(search.items())
    items.sort(key=lambda x: x.datetime, reverse=True)
    return items[:limit]


def load_bands(scene):
    """Charge VV et VH sous-échantillonnés, en dB, sur une grille commune."""
    signed = planetary_computer.sign(scene)
    keys = signed.assets.keys()
    vv_key = next((k for k in keys if k.lower() == "vv"), None)
    vh_key = next((k for k in keys if k.lower() == "vh"), None)
    if vv_key is None or vh_key is None:
        raise RuntimeError(f"Bandes VV/VH introuvables. Clés : {list(keys)}")

    def read_band(href, target_shape=None, target_transform=None, target_crs=None):
        with rasterio.open(href) as src:
            if target_shape is None:
                out_h = src.height // DOWNSAMPLE
                out_w = src.width // DOWNSAMPLE
                arr = src.read(
                    1, out_shape=(out_h, out_w),
                    resampling=rasterio.enums.Resampling.nearest
                ).astype("float32")
                transform = src.transform * src.transform.scale(DOWNSAMPLE, DOWNSAMPLE)
                return arr, transform, src.crs, src.nodata
            arr = src.read(
                1, out_shape=target_shape,
                resampling=rasterio.enums.Resampling.nearest
            ).astype("float32")
            return arr, target_transform, target_crs, src.nodata

    vv, transform, crs, nodata = read_band(signed.assets[vv_key].href)
    vh, _, _, _ = read_band(
        signed.assets[vh_key].href, vv.shape, transform, crs
    )

    # Conversion amplitude linéaire -> dB
    with np.errstate(divide="ignore", invalid="ignore"):
        vv_db = 10.0 * np.log10(np.where(vv > 0, vv, np.nan))
        vh_db = 10.0 * np.log10(np.where(vh > 0, vh, np.nan))

    if nodata is not None:
        vv_db[vv == nodata] = np.nan
        vh_db[vh == nodata] = np.nan

    # Pseudo-labels : eau si VV < seuil
    labels = np.where(np.isfinite(vv_db), (vv_db < VV_THRESHOLD_DB).astype("uint8"), 255)
    return vv_db, vh_db, labels, transform, crs


def build_dataset(vv_db, vh_db, labels, max_samples=N_SAMPLES):
    """Construit X (features) et y (labels) en écartant les pixels invalides."""
    mask = np.isfinite(vv_db) & np.isfinite(vh_db) & (labels != 255)
    X = np.column_stack([vv_db[mask], vh_db[mask]])
    y = labels[mask].astype("uint8")

    if len(y) > max_samples:
        idx = np.random.RandomState(RANDOM_STATE).choice(len(y), max_samples, replace=False)
        X, y = X[idx], y[idx]
    return X, y


def main():
    print("Recherche des scènes...")
    scenes = find_scenes(limit=2)
    if len(scenes) < 2:
        raise RuntimeError("Il faut au moins 2 scènes pour un split temporel.")

    # La plus récente = test, la précédente = train
    scene_test, scene_train = scenes[0], scenes[1]
    print(f"Train : {scene_train.id} ({scene_train.datetime})")
    print(f"Test  : {scene_test.id} ({scene_test.datetime})")

    print("Chargement des bandes (train)...")
    vv_tr, vh_tr, y_tr_full, _, _ = load_bands(scene_train)
    X_train, y_train = build_dataset(vv_tr, vh_tr, y_tr_full)

    print("Chargement des bandes (test)...")
    vv_te, vh_te, y_te_full, _, _ = load_bands(scene_test)
    X_test, y_test = build_dataset(vv_te, vh_te, y_te_full)

    print(f"Train : {len(y_train)} pixels | Test : {len(y_test)} pixels")
    print(f"Train eau : {y_train.sum()} | Test eau : {y_test.sum()}")

    print("Entraînement Random Forest...")
    clf = RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)

    print("Évaluation sur la scène de test (split temporel)...")
    y_pred = clf.predict(X_test)

    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred)

    print()
    print("=" * 60)
    print("RÉSULTATS — RANDOM FOREST FLOOD AI")
    print("=" * 60)
    print(f"Précision : {precision:.4f}")
    print(f"Rappel    : {recall:.4f}")
    print(f"F1-score  : {f1:.4f}")
    print("Matrice de confusion :")
    print(cm)
    print()
    print(classification_report(y_test, y_pred, zero_division=0))
    print("⚠️  Pseudo-labels issus du seuillage VV (-17 dB), non validés terrain.")

    # Sauvegarder le rapport
    report_path = os.path.join(OUTPUT_DIR, "rapport_random_forest_flood.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("SAHEL EYE AI — Rapport Random Forest FLOOD AI\n")
        f.write("=" * 60 + "\n")
        f.write(f"Train : {scene_train.id} ({scene_train.datetime})\n")
        f.write(f"Test  : {scene_test.id} ({scene_test.datetime})\n")
        f.write(f"Train pixels : {len(y_train)}\n")
        f.write(f"Test pixels  : {len(y_test)}\n")
        f.write(f"Précision : {precision:.4f}\n")
        f.write(f"Rappel    : {recall:.4f}\n")
        f.write(f"F1        : {f1:.4f}\n")
        f.write(f"Matrice de confusion :\n{cm}\n\n")
        f.write("LIMITES :\n")
        f.write("- Pseudo-labels issus du seuillage VV (-17 dB)\n")
        f.write("- Pas de vérité terrain validée\n")
        f.write("- Split temporel, pas aléatoire\n")
    print(f"\n✅ Rapport sauvegardé : {report_path}")


if __name__ == "__main__":
    main()
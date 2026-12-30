"""
SAHEL EYE AI — Ingestion Sentinel-1 RTC (via Planetary Computer)
Utilise la collection sentinel-1-rtc (COGs géoréférencés, amplitude linéaire),
convertit en dB, applique un seuillage simple, et sauvegarde une carte binaire eau/non-eau.

⚠️ Preuve de concept uniquement : le seuillage brut ne remplace pas
un modèle validé (Random Forest / XGBoost).
"""

import os
import numpy as np
import rasterio
import planetary_computer
from pystac_client import Client

BBOX = [13.20, 9.10, 13.60, 9.50]
COLLECTION = "sentinel-1-rtc"
STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
DATE_RANGE = "2024-01-01/2026-12-31"

# Seuil eau en dB
VV_WATER_THRESHOLD_DB = -17.0

# Facteur de sous-échantillonnage pour éviter les plantages mémoire
DOWNSAMPLE = 10

OUTPUT_DIR = "data/outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def find_scene():
    """Recherche une scène Sentinel-1 RTC récente sur la zone."""
    catalog = Client.open(STAC_URL)
    search = catalog.search(
        collections=[COLLECTION],
        bbox=BBOX,
        datetime=DATE_RANGE,
        limit=10,
    )
    items = list(search.items())
    if not items:
        raise RuntimeError("Aucune scène Sentinel-1 RTC trouvée.")
    items.sort(key=lambda x: x.datetime, reverse=True)
    best = items[0]
    print(f"Scène retenue : {best.id}")
    print(f"  Date        : {best.datetime}")
    return best


def detect_water(scene):
    """Détecte l'eau par seuillage sur la bande VV convertie en dB."""
    signed = planetary_computer.sign(scene)

    keys = signed.assets.keys()
    vv_key = None
    for k in keys:
        if k.lower() in ("vv", "iw_vv", "iw-vv"):
            vv_key = k
            break
    if vv_key is None:
        raise RuntimeError(f"Clé VV introuvable. Clés : {list(keys)}")

    vv_href = signed.assets[vv_key].href
    print(f"  Asset VV    : {vv_key} -> {vv_href[:80]}...")

    with rasterio.open(vv_href) as src:
        print(f"  CRS         : {src.crs}")
        print(f"  Transform   : {src.transform}")
        print(f"  Shape       : {src.height} x {src.width}")

        out_h = src.height // DOWNSAMPLE
        out_w = src.width // DOWNSAMPLE
        vv = src.read(
            1,
            out_shape=(out_h, out_w),
            resampling=rasterio.enums.Resampling.nearest,
        ).astype("float32")
        transform = src.transform * src.transform.scale(DOWNSAMPLE, DOWNSAMPLE)
        crs = src.crs
        nodata = src.nodata

    # Les valeurs RTC sont en amplitude linéaire -> conversion en dB
    vv_db = 10.0 * np.log10(np.where(vv > 0, vv, np.nan))
    if nodata is not None:
        vv_db[vv == nodata] = np.nan

    # Debug distribution
    valid = vv_db[np.isfinite(vv_db)]
    if valid.size > 0:
        print(f"  VV dB min/max/mean : {valid.min():.2f} / {valid.max():.2f} / {valid.mean():.2f}")
        print(f"  Percentiles 1,5,10,50 : {np.percentile(valid, [1, 5, 10, 50])}")

    water = np.where(np.isfinite(vv_db), vv_db < VV_WATER_THRESHOLD_DB, False)
    water = water.astype("uint8")

    return water, vv_db, transform, crs


def save_water(water, transform, crs, scene_id):
    """Sauvegarde la carte binaire eau/non-eau en GeoTIFF."""
    out_path = os.path.join(OUTPUT_DIR, f"water_{scene_id}.tif")
    with rasterio.open(
        out_path,
        "w",
        driver="GTiff",
        height=water.shape[0],
        width=water.shape[1],
        count=1,
        dtype="uint8",
        crs=crs,
        transform=transform,
        nodata=0,
    ) as dst:
        dst.write(water, 1)
    return out_path


def main():
    scene = find_scene()
    print("Détection de l'eau par seuillage VV...")
    water, vv_db, transform, crs = detect_water(scene)

    total = water.size
    wcount = int(water.sum())
    ratio = 100.0 * wcount / total if total else 0.0

    print(f"Pixels totaux     : {total}")
    print(f"Pixels eau        : {wcount} ({ratio:.2f} %)")
    print(f"Seuil VV utilisé  : {VV_WATER_THRESHOLD_DB} dB")

    out = save_water(water, transform, crs, scene.id)
    print(f"✅ Carte eau sauvegardée : {out}")


if __name__ == "__main__":
    main()
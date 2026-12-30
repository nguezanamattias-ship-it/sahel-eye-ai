"""
SAHEL EYE AI — Ingestion Sentinel-2
Télécharge une scène Sentinel-2 L2A sur Garoua via STAC, calcule le NDVI,
masque les nuages et sauvegarde le résultat dans data/outputs/.
"""

import os
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from pystac_client import Client

# --- Zone pilote : Garoua et environs (bbox approximative) ---
BBOX = [13.20, 9.10, 13.60, 9.50]  # [ouest, sud, est, nord]
COLLECTION = "sentinel-2-l2a"
STAC_URL = "https://earth-search.aws.element84.com/v1"
DATE_RANGE = "2024-01-01/2026-12-31"
MAX_CLOUD = 30

OUTPUT_DIR = "data/outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def find_scene():
    """Recherche la scène la moins nuageuse sur la zone et la période."""
    print(f"Connexion au catalogue STAC : {STAC_URL}")
    catalog = Client.open(STAC_URL)

    search = catalog.search(
        collections=[COLLECTION],
        bbox=BBOX,
        datetime=DATE_RANGE,
        query={"eo:cloud_cover": {"lt": MAX_CLOUD}},
        limit=10,
    )
    items = list(search.items())

    if not items:
        raise RuntimeError("Aucune scène trouvée pour ces critères.")

    items.sort(key=lambda x: x.properties.get("eo:cloud_cover", 100))
    best = items[0]
    print(f"Scène retenue : {best.id}")
    print(f"  Date        : {best.datetime}")
    print(f"  Nuages      : {best.properties.get('eo:cloud_cover')} %")
    return best


def read_band(href, target_shape=None, target_transform=None, target_crs=None):
    """Lit une bande et la reprojette sur une grille de référence si besoin."""
    with rasterio.open(href) as src:
        if target_shape is None:
            return src.read(1).astype("float32"), src.transform, src.crs

        data = np.empty(target_shape, dtype="float32")
        reproject(
            source=rasterio.band(src, 1),
            destination=data,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=target_transform,
            dst_crs=target_crs,
            resampling=Resampling.bilinear,
        )
        return data, target_transform, target_crs


def compute_ndvi(scene):
    """Calcule le NDVI (NIR - RED) / (NIR + RED) avec masque nuages SCL."""
    # Les clés d'assets sur earth-search v1 sont généralement "nir", "red", "scl"
    keys = scene.assets.keys()
    nir_key = "nir" if "nir" in keys else "B08"
    red_key = "red" if "red" in keys else "B04"
    scl_key = "scl" if "scl" in keys else "SCL"

    nir_href = scene.assets[nir_key].href
    red_href = scene.assets[red_key].href
    scl_href = scene.assets[scl_key].href

    with rasterio.open(nir_href) as src:
        nir = src.read(1).astype("float32")
        transform = src.transform
        crs = src.crs
        shape = nir.shape

    red, _, _ = read_band(red_href, shape, transform, crs)
    scl, _, _ = read_band(scl_href, shape, transform, crs)

    # Masque nuages (SCL 8, 9, 10)
    valid = ~np.isin(scl.astype("int16"), [8, 9, 10])
    nir = np.where(valid, nir, np.nan)
    red = np.where(valid, red, np.nan)

    with np.errstate(divide="ignore", invalid="ignore"):
        ndvi = (nir - red) / (nir + red)
    ndvi = np.where(np.isfinite(ndvi), ndvi, -9999.0).astype("float32")

    return ndvi, transform, crs


def save_ndvi(ndvi, transform, crs, scene_id):
    """Sauvegarde le NDVI en GeoTIFF."""
    out_path = os.path.join(OUTPUT_DIR, f"ndvi_{scene_id}.tif")
    with rasterio.open(
        out_path,
        "w",
        driver="GTiff",
        height=ndvi.shape[0],
        width=ndvi.shape[1],
        count=1,
        dtype="float32",
        crs=crs,
        transform=transform,
        nodata=-9999.0,
    ) as dst:
        dst.write(ndvi, 1)
    return out_path


def main():
    scene = find_scene()
    print("Calcul du NDVI...")
    ndvi, transform, crs = compute_ndvi(scene)

    valid = ndvi[ndvi != -9999.0]
    if valid.size == 0:
        print("⚠️  Aucun pixel valide (tout est masqué).")
        return

    print(f"NDVI valide : {valid.size} pixels")
    print(f"  min   = {valid.min():.3f}")
    print(f"  max   = {valid.max():.3f}")
    print(f"  mean  = {valid.mean():.3f}")

    out = save_ndvi(ndvi, transform, crs, scene.id)
    print(f"✅ NDVI sauvegardé : {out}")


if __name__ == "__main__":
    main()
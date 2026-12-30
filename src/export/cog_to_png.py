"""
SAHEL EYE AI — Conversion GeoTIFF → PNG pour affichage Leaflet
Convertit les cartes raster (eau détectée, NDVI) en PNG colorés avec transparence,
calcule les bounds géographiques exacts (WGS84) et les sauvegarde dans bounds.json.

Palettes :
- Eau détectée : bleu semi-transparent sur fond transparent
- NDVI : dégradé rouge (faible) → orange → vert (élevé)

Les bounds sont calculés depuis le CRS du GeoTIFF source via reprojection WGS84.
"""

import os
import glob
import json
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from PIL import Image

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "outputs")
FRONTEND_LAYERS = os.path.join(PROJECT_ROOT, "frontend", "assets", "layers")

os.makedirs(FRONTEND_LAYERS, exist_ok=True)


def get_wgs84_bounds(tif_path):
    """Retourne les bounds WGS84 [ouest, sud, est, nord] d'un GeoTIFF."""
    with rasterio.open(tif_path) as src:
        bounds = src.bounds  # (left, bottom, right, top) dans le CRS source
        try:
            # Convertir les bounds vers WGS84 (EPSG:4326)
            wgs84 = transform_bounds(src.crs, "EPSG:4326", *bounds)
            # wgs84 = (left, bottom, right, top)
            return [wgs84[1], wgs84[0], wgs84[3], wgs84[2]]  # [sud, ouest, nord, est]
        except Exception as e:
            print(f"⚠️  Transformation bounds impossible : {e}")
            return None


def tif_to_png_water(tif_path, png_path):
    """Convertit une carte binaire eau (uint8, 0/1) en PNG bleu transparent."""
    with rasterio.open(tif_path) as src:
        data = src.read(1)
        # Sous-échantillonnage pour garder un PNG léger (max 2000 px de large)
        step = max(1, src.width // 2000)
        data = data[::step, ::step]
        height, width = data.shape

        rgba = np.zeros((height, width, 4), dtype=np.uint8)
        water_mask = data > 0
        rgba[water_mask, 0] = 56    # R
        rgba[water_mask, 1] = 189   # G
        rgba[water_mask, 2] = 248   # B
        rgba[water_mask, 3] = 220   # Alpha (plus opaque)

        img = Image.fromarray(rgba, mode="RGBA")
        img.save(png_path, "PNG")

    return png_path


def tif_to_png_ndvi(tif_path, png_path):
    """Convertit un NDVI (float, -1 à 1) en PNG avec palette rouge→orange→vert."""
    with rasterio.open(tif_path) as src:
        data = src.read(1).astype("float32")
        nodata = src.nodata
        if nodata is not None:
            data[data == nodata] = np.nan

        step = max(1, src.width // 2000)
        data = data[::step, ::step]
        height, width = data.shape

        rgba = np.zeros((height, width, 4), dtype=np.uint8)
        valid = np.isfinite(data)

        r = np.zeros_like(data)
        g = np.zeros_like(data)
        b = np.zeros_like(data)

        mask_low = valid & (data <= 0.15)
        r[mask_low], g[mask_low], b[mask_low] = 239, 68, 68

        mask_mid = valid & (data > 0.15) & (data <= 0.30)
        r[mask_mid], g[mask_mid], b[mask_mid] = 245, 158, 11

        mask_high = valid & (data > 0.30) & (data <= 0.60)
        r[mask_high], g[mask_high], b[mask_high] = 16, 185, 129

        mask_vhigh = valid & (data > 0.60)
        r[mask_vhigh], g[mask_vhigh], b[mask_vhigh] = 6, 95, 70

        rgba[valid, 0] = r[valid].astype("uint8")
        rgba[valid, 1] = g[valid].astype("uint8")
        rgba[valid, 2] = b[valid].astype("uint8")
        rgba[valid, 3] = 200

        img = Image.fromarray(rgba, mode="RGBA")
        img.save(png_path, "PNG")

    return png_path


def find_latest(pattern):
    files = sorted(glob.glob(os.path.join(OUTPUT_DIR, pattern)))
    return files[-1] if files else None


def main():
    print("=== SAHEL EYE AI — Conversion GeoTIFF → PNG ===")
    print(f"Source : {OUTPUT_DIR}")
    print(f"Sortie : {FRONTEND_LAYERS}")
    print()

    bounds_info = {}

    # Eau détectée
    water_tif = find_latest("water_*.tif")
    if water_tif:
        png_name = "water_layer.png"
        out = os.path.join(FRONTEND_LAYERS, png_name)
        tif_to_png_water(water_tif, out)
        bounds = get_wgs84_bounds(water_tif)
        bounds_info["water"] = bounds
        print(f"✅ Eau détectée : {os.path.basename(water_tif)} → {png_name}")
        if bounds:
            print(f"   Bounds WGS84 : {bounds}")
    else:
        print("⚠️  Aucun GeoTIFF 'water_*.tif' trouvé.")

    # NDVI
    ndvi_tif = find_latest("ndvi_*.tif")
    if ndvi_tif:
        png_name = "ndvi_layer.png"
        out = os.path.join(FRONTEND_LAYERS, png_name)
        tif_to_png_ndvi(ndvi_tif, out)
        bounds = get_wgs84_bounds(ndvi_tif)
        bounds_info["ndvi"] = bounds
        print(f"✅ NDVI : {os.path.basename(ndvi_tif)} → {png_name}")
        if bounds:
            print(f"   Bounds WGS84 : {bounds}")
    else:
        print("⚠️  Aucun GeoTIFF 'ndvi_*.tif' trouvé.")

    # Sauvegarder bounds.json
    bounds_path = os.path.join(FRONTEND_LAYERS, "bounds.json")
    with open(bounds_path, "w", encoding="utf-8") as f:
        json.dump(bounds_info, f, indent=2)
    print(f"\n✅ Bounds sauvegardés : {bounds_path}")


if __name__ == "__main__":
    main()
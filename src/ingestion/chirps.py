"""
SAHEL EYE AI — Ingestion CHIRPS v3 (miroir Digital Atlas S3)
Télécharge les COG mensuels CHIRPS v3 depuis le bucket S3 public de Digital Atlas,
extrait les précipitations sur Garoua, calcule le cumul annuel, l'anomalie
et un SPI simplifié.

⚠️ Le SPI calculé ici est une version simplifiée (z-score sur fenêtre glissante).
Ce n'est pas un SPI standardisé officiel (qui nécessite une distribution Gamma
sur 30 ans de données). Il est destiné à un prototype et doit être validé.
"""

import os
import numpy as np
import rasterio
from rasterio.windows import Window
import requests
from datetime import datetime, timedelta

# Point central de la zone pilote : Garoua
LAT = 9.30
LON = 13.40

# Période d'analyse : 12 derniers mois
END_DATE = datetime(2026, 12, 31)
START_DATE = END_DATE - timedelta(days=365)

# URL de base du miroir S3 public Digital Atlas (CHIRPS v3 mensuel, Afrique)
BASE_URL = (
    "https://digital-atlas.s3.amazonaws.com/"
    "domain=climate/type=observational/source=chirps-chirts-era5/"
    "region=africa/processing=monthly/variable=PTOT"
)

OUTPUT_DIR = "data/outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def build_month_list(start, end):
    """Construit la liste des mois (YYYY, MM) entre start et end."""
    months = []
    current = start.replace(day=1)
    while current <= end:
        months.append((current.year, current.month))
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1)
        else:
            current = current.replace(month=current.month + 1)
    return months


def download_month(year, month):
    """Télécharge le COG mensuel CHIRPS v3 pour un mois donné."""
    filename = f"PTOT-{year}-{month:02d}.tif"
    url = f"{BASE_URL}/{filename}"
    local_path = os.path.join(OUTPUT_DIR, f"chirps_{year}_{month:02d}.tif")

    if os.path.exists(local_path):
        print(f"  {year}-{month:02d} : déjà téléchargé")
        return local_path

    print(f"  Téléchargement {year}-{month:02d}...")
    try:
        response = requests.get(url, timeout=120)
        if response.status_code != 200:
            print(f"  ⚠️  Fichier non disponible ({response.status_code}) : {url}")
            return None
        with open(local_path, "wb") as f:
            f.write(response.content)
        return local_path
    except Exception as e:
        print(f"  ⚠️  Erreur téléchargement {year}-{month:02d} : {e}")
        return None


def extract_point_value(tif_path, lat, lon):
    """Extrait la valeur de précipitation au point (lat, lon)."""
    with rasterio.open(tif_path) as src:
        row, col = src.index(lon, lat)
        window = Window(col, row, 1, 1)
        value = src.read(1, window=window)[0, 0]
        nodata = src.nodata
        if nodata is not None and value == nodata:
            return None
        return float(value)


def compute_spi_3m(values):
    """Calcule un SPI simplifié sur 3 mois (z-score).

    ⚠️ Retourne None si moins de 6 mois sont disponibles : un SPI calculé
    sur trop peu de mois n'a pas de sens climatologique.
    """
    if len(values) < 6:
        return None
    arr = np.array(values, dtype="float32")
    cum3 = np.convolve(arr, np.ones(3), mode="valid")
    if len(cum3) < 2:
        return None
    mean = float(np.mean(cum3))
    std = float(np.std(cum3))
    if std == 0:
        return None
    return float((cum3[-1] - mean) / std)


def main():
    print("Récupération des précipitations CHIRPS v3 (miroir Digital Atlas)...")
    print(f"Point : lat={LAT}, lon={LON}")
    print(f"Période : {START_DATE.strftime('%Y-%m-%d')} → {END_DATE.strftime('%Y-%m-%d')}")

    months = build_month_list(START_DATE, END_DATE)
    print(f"Mois à analyser : {len(months)}")

    monthly_values = []
    month_labels = []

    for year, month in months:
        tif_path = download_month(year, month)
        if tif_path is None:
            continue
        try:
            value = extract_point_value(tif_path, LAT, LON)
            if value is not None:
                monthly_values.append(value)
                month_labels.append(f"{year}-{month:02d}")
                print(f"  {year}-{month:02d} : {value:.2f} mm")
        except Exception as e:
            print(f"  Erreur sur {year}-{month:02d} : {e}")

    if not monthly_values:
        print("❌ Aucune valeur extraite.")
        return

    total = sum(monthly_values)
    mean = float(np.mean(monthly_values))
    std = float(np.std(monthly_values))

    print()
    print("=" * 60)
    print("CHIRPS v3 — PRÉCIPITATIONS MENSUELLES (Garoua)")
    print("=" * 60)
    print(f"Mois analysés     : {len(monthly_values)}")
    print(f"Cumul total       : {total:.2f} mm")
    print(f"Moyenne mensuelle : {mean:.2f} mm")
    print(f"Écart-type        : {std:.2f} mm")

    spi = compute_spi_3m(monthly_values)
    if spi is not None:
        print(f"SPI simplifié (3 mois) : {spi:.2f}")
        if spi < -1.5:
            print("  → Sécheresse sévère (SPI < -1.5)")
        elif spi < -1.0:
            print("  → Sécheresse modérée (SPI < -1.0)")
        elif spi < 0:
            print("  → Déficit pluviométrique léger")
        else:
            print("  → Conditions normales ou excédentaires")
    else:
        print("SPI : NON CALCULÉ — moins de 6 mois de données disponibles.")
        print("  → Un SPI sur moins de 6 mois n'a pas de sens climatologique.")
        print("  → Il faut au minimum 12 mois (idéalement 30 ans) pour interpréter.")

    report_path = os.path.join(OUTPUT_DIR, "rapport_chirps_spi.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("SAHEL EYE AI — Rapport CHIRPS v3 et SPI simplifié\n")
        f.write("=" * 60 + "\n")
        f.write(f"Point : lat={LAT}, lon={LON}\n")
        f.write(f"Période : {START_DATE.strftime('%Y-%m-%d')} → {END_DATE.strftime('%Y-%m-%d')}\n")
        f.write(f"Mois analysés : {len(monthly_values)}\n")
        for m, v in zip(month_labels, monthly_values):
            f.write(f"  {m} : {v:.2f} mm\n")
        f.write(f"\nCumul total : {total:.2f} mm\n")
        f.write(f"Moyenne mensuelle : {mean:.2f} mm\n")
        f.write(f"Écart-type : {std:.2f} mm\n")
        if spi is not None:
            f.write(f"SPI simplifié (3 mois) : {spi:.2f}\n")
        else:
            f.write("SPI simplifié : NON CALCULÉ (moins de 6 mois de données)\n")
            f.write("  → Un SPI sur moins de 6 mois n'a pas de sens climatologique.\n")
            f.write("  → Il faut au minimum 12 mois (idéalement 30 ans) pour interpréter.\n")
        f.write("\nLIMITES :\n")
        f.write("- SPI simplifié (z-score), pas le SPI standardisé officiel\n")
        f.write("- CHIRPS = estimation satellitaire, pas mesure de station\n")
        f.write("- Point unique (Garoua centre), pas moyenne spatiale\n")
    print(f"\n✅ Rapport sauvegardé : {report_path}")


if __name__ == "__main__":
    main()
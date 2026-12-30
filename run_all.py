"""
SAHEL EYE AI — Script d'orchestration
Lance tout le pipeline dans l'ordre :
  1. Ingestion Sentinel-2 (NDVI)
  2. Ingestion CHIRPS v3 (précipitations + SPI)
  3. Ingestion Sentinel-1 RTC (eau détectée)
  4. Moteur de fusion (fiche de synthèse)
  5. Modèle Random Forest FLOOD AI

Usage :
    python run_all.py
"""

import subprocess
import sys
import time

STEPS = [
    ("Ingestion Sentinel-2 (NDVI)", "src\\ingestion\\sentinel2.py"),
    ("Ingestion CHIRPS v3 (précipitations)", "src\\ingestion\\chirps.py"),
    ("Ingestion Sentinel-1 RTC (eau)", "src\\ingestion\\sentinel1.py"),
    ("Moteur de fusion", "src\\fusion\\moteur_decision.py"),
    ("Random Forest FLOOD AI", "src\\models\\flood\\random_forest.py"),
]


def run_step(name, script):
    print()
    print("=" * 70)
    print(f"ETAPE : {name}")
    print(f"SCRIPT: {script}")
    print("=" * 70)
    t0 = time.time()
    result = subprocess.run([sys.executable, script])
    elapsed = time.time() - t0
    print(f"[{name}] termine en {elapsed:.1f} s (code {result.returncode})")
    return result.returncode == 0


def main():
    print("SAHEL EYE AI — Pipeline complet")
    print(f"Python : {sys.executable}")
    print(f"Etapes : {len(STEPS)}")

    failures = []
    for name, script in STEPS:
        ok = run_step(name, script)
        if not ok:
            failures.append(name)

    print()
    print("=" * 70)
    print("RESUME DU PIPELINE")
    print("=" * 70)
    if not failures:
        print("Toutes les etapes ont reussi.")
        print("Resultats dans data/outputs/")
    else:
        print("Etapes en echec :")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
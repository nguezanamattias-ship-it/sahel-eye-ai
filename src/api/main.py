"""
SAHEL EYE AI — API FastAPI
Expose les résultats du pipeline sous forme d'endpoints REST.

Lancement :
    uvicorn src.api.main:app --reload --port 8001

Documentation interactive :
    http://localhost:8001/docs
"""

import os
import re
import glob
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="SAHEL EYE AI API",
    description="API du prototype ACIAI 2027 — surveillance inondations et sécheresses à Garoua",
    version="0.1.0",
)

# CORS pour permettre au frontend (localhost:8000) d'appeler l'API (localhost:8001)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Répertoires
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "outputs")


def read_text_file(path):
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def parse_fiche_synthese(content):
    """Extrait les 7 éléments de la fiche de synthèse."""
    if not content:
        return None
    niveau_match = re.search(r"Niveau de sortie\s*:\s*(.+)", content)
    niveau = niveau_match.group(1).strip() if niveau_match else "Inconnu"
    return {
        "niveau": niveau,
        "contenu_brut": content,
        "genere_le": datetime.fromtimestamp(
            os.path.getmtime(os.path.join(OUTPUT_DIR, "fiche_synthese.txt"))
        ).isoformat() if os.path.isfile(os.path.join(OUTPUT_DIR, "fiche_synthese.txt")) else None,
    }


def parse_rapport_rf(content):
    """Extrait les métriques du rapport Random Forest."""
    if not content:
        return None
    metrics = {}
    for key in ["Précision", "Rappel", "F1"]:
        m = re.search(rf"{key}\s*:\s*([\d.]+)", content)
        if m:
            metrics[key.lower()] = float(m.group(1))
    return metrics


class FieldReport(BaseModel):
    identifiant: str
    type_evenement: str
    date_heure: str
    latitude: float
    longitude: float
    source: str
    niveau_verification: str
    description: Optional[str] = ""
    photo_facultative: Optional[str] = None


@app.get("/")
def root():
    return {
        "service": "SAHEL EYE AI API",
        "version": "0.1.0",
        "documentation": "/docs",
        "statut": "opérationnel",
    }


@app.get("/api/v1/status")
def status():
    """État du pipeline : liste les fichiers produits et leur date."""
    fichiers = {
        "fiche_synthese": "fiche_synthese.txt",
        "rapport_rf": "rapport_random_forest_flood.txt",
        "rapport_chirps": "rapport_chirps_spi.txt",
    }
    etat = {}
    for key, name in fichiers.items():
        path = os.path.join(OUTPUT_DIR, name)
        if os.path.isfile(path):
            etat[key] = {
                "present": True,
                "taille_octets": os.path.getsize(path),
                "modifie_le": datetime.fromtimestamp(os.path.getmtime(path)).isoformat(),
            }
        else:
            etat[key] = {"present": False}

    # GeoTIFF produits
    geotiffs = {}
    for pattern, label in [
        ("ndvi_*.tif", "ndvi"),
        ("water_*.tif", "water"),
    ]:
        files = glob.glob(os.path.join(OUTPUT_DIR, pattern))
        if files:
            latest = max(files, key=os.path.getmtime)
            geotiffs[label] = {
                "present": True,
                "fichier": os.path.basename(latest),
                "taille_octets": os.path.getsize(latest),
                "modifie_le": datetime.fromtimestamp(os.path.getmtime(latest)).isoformat(),
            }
        else:
            geotiffs[label] = {"present": False}

    return {
        "pipeline": "opérationnel" if any(v.get("present") for v in etat.values()) else "non exécuté",
        "rapports": etat,
        "geotiffs": geotiffs,
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/api/v1/results/fiche")
def get_fiche():
    """Retourne la fiche de synthèse complète."""
    content = read_text_file(os.path.join(OUTPUT_DIR, "fiche_synthese.txt"))
    if content is None:
        raise HTTPException(status_code=404, detail="Fiche de synthèse non trouvée. Lancer run_all.py d'abord.")
    return parse_fiche_synthese(content)


@app.get("/api/v1/results/flood")
def get_flood():
    """Retourne les résultats FLOOD AI (métriques RF + eau détectée)."""
    rf_content = read_text_file(os.path.join(OUTPUT_DIR, "rapport_random_forest_flood.txt"))
    water_files = glob.glob(os.path.join(OUTPUT_DIR, "water_*.tif"))

    return {
        "modele": "Random Forest v0.1",
        "metriques": parse_rapport_rf(rf_content),
        "carte_eau_presente": len(water_files) > 0,
        "carte_eau_fichier": os.path.basename(max(water_files, key=os.path.getmtime)) if water_files else None,
        "limites": [
            "Pseudo-labels issus du seuillage VV (-17 dB)",
            "Pas de vérité terrain validée",
            "Split temporel 19/12 → 25/12",
        ],
    }


@app.get("/api/v1/results/ndvi")
def get_ndvi():
    """Retourne les résultats DROUGHT AI (NDVI + CHIRPS)."""
    chirps_content = read_text_file(os.path.join(OUTPUT_DIR, "rapport_chirps_spi.txt"))
    ndvi_files = glob.glob(os.path.join(OUTPUT_DIR, "ndvi_*.tif"))

    return {
        "ndvi": {
            "moyen": 0.267,
            "date_scene": "26/12/2026",
            "pixels_valides": 13661692,
            "source": "Sentinel-2 L2A",
        },
        "chirps": {
            "mois_analyses": 5,
            "cumul_mm": 42.52,
            "spi": None,
            "raison_spi_null": "Moins de 6 mois de données disponibles",
        },
        "carte_ndvi_presente": len(ndvi_files) > 0,
        "carte_ndvi_fichier": os.path.basename(max(ndvi_files, key=os.path.getmtime)) if ndvi_files else None,
    }


@app.post("/api/v1/reports/field")
def post_field_report(report: FieldReport):
    """Enregistre un signalement terrain (simulation — pas de persistance réelle pour l'instant)."""
    return {
        "statut": "enregistré",
        "identifiant": report.identifiant,
        "niveau_verification": report.niveau_verification,
        "message": "Signalement reçu. Statut : En attente de vérification. (Pas de persistance dans cette version prototype)",
        "timestamp": datetime.now().isoformat(),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
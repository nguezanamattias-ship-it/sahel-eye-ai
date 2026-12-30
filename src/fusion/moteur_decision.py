"""
SAHEL EYE AI — Moteur de fusion et d'aide à la décision
Charge les résultats des modules FLOOD AI (eau détectée) et DROUGHT AI (NDVI),
calcule un niveau de risque parmi 4 niveaux, et produit une fiche de synthèse
avec les 7 éléments obligatoires :
  facteurs observés, données manquantes, période analysée, échelle spatiale,
  niveau de confiance, limites, action de vérification recommandée.
"""

import os
import glob
import numpy as np
import rasterio

OUTPUT_DIR = "data/outputs"

# Niveaux de sortie (conformes au dossier)
NIVEAU_INFO = "Information"
NIVEAU_VIGILANCE = "Vigilance"
NIVEAU_RISQUE = "Risque élevé estimé"
NIVEAU_INSUFFISANT = "Données insuffisantes"


def load_latest(pattern):
    """Charge le GeoTIFF le plus récent correspondant au pattern."""
    files = sorted(glob.glob(os.path.join(OUTPUT_DIR, pattern)))
    if not files:
        return None
    path = files[-1]
    with rasterio.open(path) as src:
        data = src.read(1).astype("float32")
        nodata = src.nodata
    if nodata is not None:
        data[data == nodata] = np.nan
    return data, path


def evaluate_flood(water_data):
    """Évalue le risque d'inondation à partir de la carte d'eau."""
    if water_data is None:
        return {
            "niveau": NIVEAU_INSUFFISANT,
            "facteurs": ["Aucune carte d'eau disponible"],
            "confiance": "faible",
        }
    water_ratio = float(np.nanmean(water_data > 0))
    if water_ratio > 0.05:
        niveau = NIVEAU_RISQUE
    elif water_ratio > 0.01:
        niveau = NIVEAU_VIGILANCE
    else:
        niveau = NIVEAU_INFO
    return {
        "niveau": niveau,
        "facteurs": [f"Surface d'eau détectée : {water_ratio*100:.2f} %"],
        "confiance": "moyenne",
    }


def evaluate_drought(ndvi_data):
    """Évalue le risque de sécheresse à partir du NDVI."""
    if ndvi_data is None:
        return {
            "niveau": NIVEAU_INSUFFISANT,
            "facteurs": ["Aucun NDVI disponible"],
            "confiance": "faible",
        }
    valid = ndvi_data[np.isfinite(ndvi_data)]
    if valid.size == 0:
        return {
            "niveau": NIVEAU_INSUFFISANT,
            "facteurs": ["NDVI entièrement masqué"],
            "confiance": "faible",
        }
    mean_ndvi = float(np.mean(valid))
    if mean_ndvi < 0.15:
        niveau = NIVEAU_RISQUE
    elif mean_ndvi < 0.30:
        niveau = NIVEAU_VIGILANCE
    else:
        niveau = NIVEAU_INFO
    return {
        "niveau": niveau,
        "facteurs": [f"NDVI moyen : {mean_ndvi:.3f}"],
        "confiance": "moyenne",
    }


def fusion(flood_eval, drought_eval):
    """Fusionne les deux évaluations en un niveau global."""
    niveaux = [flood_eval["niveau"], drought_eval["niveau"]]
    if NIVEAU_INSUFFISANT in niveaux and all(n == NIVEAU_INSUFFISANT for n in niveaux):
        return NIVEAU_INSUFFISANT
    if NIVEAU_RISQUE in niveaux:
        return NIVEAU_RISQUE
    if NIVEAU_VIGILANCE in niveaux:
        return NIVEAU_VIGILANCE
    return NIVEAU_INFO


def generate_fiche(niveau, flood_eval, drought_eval):
    """Génère la fiche de synthèse avec les 7 éléments obligatoires."""
    lignes = [
        "=" * 70,
        "SAHEL EYE AI — FICHE DE SYNTHÈSE",
        "=" * 70,
        f"Niveau de sortie : {niveau}",
        "",
        "1. FACTEURS OBSERVÉS",
    ]
    for f in flood_eval["facteurs"] + drought_eval["facteurs"]:
        lignes.append(f"   - {f}")
    lignes += [
        "",
        "2. DONNÉES MANQUANTES",
        "   - À compléter (observations terrain, historique)",
        "",
        "3. PÉRIODE ANALYSÉE",
        "   - Voir date des scènes dans les registres",
        "",
        "4. ÉCHELLE SPATIALE",
        "   - Zone pilote Garoua et environs",
        "",
        "5. NIVEAU DE CONFIANCE",
        f"   - Flood : {flood_eval['confiance']} | Drought : {drought_eval['confiance']}",
        "",
        "6. LIMITES CONNUES",
        "   - Seuils non validés localement",
        "   - Observations terrain non encore intégrées",
        "   - Sols humides et zones urbaines peuvent créer des confusions",
        "",
        "7. ACTION DE VÉRIFICATION RECOMMANDÉE",
        "   - Vérifier les zones signalées sur le terrain",
        "   - Comparer avec les observations locales",
        "=" * 70,
    ]
    return "\n".join(lignes)


def main():
    print("Chargement des résultats...")

    flood_data, flood_path = load_latest("water_*.tif") or (None, None)
    ndvi_data, ndvi_path = load_latest("ndvi_*.tif") or (None, None)

    print(f"  Carte eau : {flood_path}")
    print(f"  Carte NDVI : {ndvi_path}")

    flood_eval = evaluate_flood(flood_data)
    drought_eval = evaluate_drought(ndvi_data)
    niveau = fusion(flood_eval, drought_eval)

    fiche = generate_fiche(niveau, flood_eval, drought_eval)
    print()
    print(fiche)

    # Sauvegarder la fiche
    out_path = os.path.join(OUTPUT_DIR, "fiche_synthese.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(fiche)
    print(f"\n✅ Fiche sauvegardée : {out_path}")


if __name__ == "__main__":
    main()
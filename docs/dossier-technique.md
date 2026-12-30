\# SAHEL EYE AI — Dossier technique



\*\*Cadre\*\* : Challenge Interuniversitaire IA — ACIAI 2027

\*\*Zone pilote\*\* : Garoua et environs, Région du Nord Cameroun

\*\*Risques ciblés\*\* : Inondations et sécheresses / stress hydrique agricole

\*\*Date\*\* : 30 décembre 2026

\*\*Statut\*\* : Version de travail — résultats réels obtenus



\---



\## 1. Résumé exécutif



SAHEL EYE AI est une plateforme d'aide à la décision qui combine données satellitaires, météorologiques et géographiques pour surveiller deux familles de risques dans la région du Nord Cameroun : inondations (FLOOD AI) et sécheresses (DROUGHT AI).



Le pipeline complet est opérationnel :

\- \*\*Ingestion Sentinel-2\*\* : calcul du NDVI avec masque nuages

\- \*\*Ingestion Sentinel-1 RTC\*\* : détection de l'eau par seuillage VV

\- \*\*Fusion\*\* : fiche de synthèse à 4 niveaux

\- \*\*Modèle Random Forest\*\* : classification eau/non-eau avec split temporel



\*\*Avertissement\*\* : les résultats présentés sont des résultats de prototype. Ils ne remplacent pas une validation terrain. Les métriques du Random Forest sont issues de pseudo-labels (seuillage VV) et non d'une vérité terrain validée.



\---



\## 2. Démarche et principes



\- \*\*Data-centric avant model-centric\*\* : données réelles d'abord, modèles ensuite

\- \*\*Traçabilité\*\* : chaque résultat porte date, source, résolution, version, limites

\- \*\*Prudence\*\* : pas de prédiction garantie, alertes simulées étiquetées

\- \*\*Validation locale\*\* : seuils non inventés, à valider avec spécialistes

\- \*\*Reproductibilité\*\* : pipeline reproductible via `run\_all.py`



\---



\## 3. Sources de données



| Source | Donnée | Usage | Statut |

|---|---|---|---|

| Sentinel-2 | Multispectral (NIR, RED) | NDVI | ✅ Testé |

| Sentinel-1 RTC | Radar VV/VH | Détection eau | ✅ Testé |

| CHIRPS v3 | Précipitations | Anomalies pluie | À intégrer |

| ERA5-Land | Réanalyse météo | Contexte climatique | À intégrer |

| SRTM | Altitude | Pente, exposition | À intégrer |

| OpenStreetMap | Routes, hydrographie | Exposition | À intégrer |

| Observations locales | Photos, GPS | Validation terrain | À organiser |



Détails complets dans `docs/registre-donnees.md`.



\---



\## 4. Architecture fonctionnelle



Six couches :

1\. \*\*Sources\*\* : Sentinel-1, Sentinel-2, CHIRPS, ERA5-Land, SRTM, OSM, terrain

2\. \*\*Ingestion\*\* : Python, STAC, Planetary Computer

3\. \*\*Prétraitement\*\* : Rasterio, GDAL, GeoPandas, NumPy

4\. \*\*Moteurs IA\*\* : FLOOD AI, DROUGHT AI

5\. \*\*Fusion\*\* : moteur de décision

6\. \*\*Présentation\*\* : React + Leaflet (à venir), rapports



Flux : récupération → contrôle qualité → indicateurs → inférence → fusion → stockage → affichage → vérification terrain.



\---



\## 5. Module FLOOD AI — inondations



\### 5.1 Mission

Détecter les surfaces d'eau et estimer la susceptibilité aux inondations.



\### 5.2 Produits distingués

\- \*\*Eau détectée\*\* : surface classée eau à une date

\- \*\*Changement de surface d'eau\*\* : différence entre deux dates

\- \*\*Susceptibilité\*\* : estimation relative (à venir avec SRTM + OSM)



\### 5.3 Implémentation actuelle



\*\*Seuillage radar (preuve de concept)\*\*

\- Script : `src/ingestion/sentinel1.py`

\- Source : Sentinel-1 RTC (Planetary Computer)

\- Seuil : VV < -17 dB

\- Scène test : 25/12/2026

\- Résultat : 62 507 pixels d'eau (0,88 %)



\*\*Random Forest (modèle de référence)\*\*

\- Script : `src/models/flood/random\_forest.py`

\- Variables : VV (dB), VH (dB)

\- Split temporel : train 19/12, test 25/12

\- Précision : 0,9890

\- Rappel : 0,9954

\- F1-score : 0,9921



\### 5.4 Limites

\- Pseudo-labels issus du seuillage VV (-17 dB)

\- Pas de vérité terrain validée

\- Split temporel sur 6 jours seulement

\- Zones urbaines et sols humides peuvent créer des confusions



\---



\## 6. Module DROUGHT AI — sécheresses



\### 6.1 Mission

Surveiller les anomalies de végétation et de précipitations.



\### 6.2 Implémentation actuelle



\*\*NDVI Sentinel-2\*\*

\- Script : `src/ingestion/sentinel2.py`

\- Formule : (NIR - RED) / (NIR + RED)

\- Masque nuages : SCL (bandes 8, 9, 10)

\- Scène test : 26/12/2026

\- NDVI moyen : 0,267

\- Pixels valides : 13 661 692



### 6.3 Indicateurs implémentés

- **NDVI Sentinel-2** : ✅ implémenté (`src/ingestion/sentinel2.py`)
- **CHIRPS v3 précipitations** : ✅ implémenté (`src/ingestion/chirps.py`)
- **SPI simplifié** : ✅ implémenté avec garde-fou (< 6 mois → non calculé)
- **Anomalie de pluie** : à intégrer (nécessite référence climatologique longue)
- **Humidité des sols (SMAP)** : à intégrer
- **Température de surface** : à intégrer



\### 6.4 Limites

\- NDVI seul ne prouve pas une sécheresse

\- Dépend du type de couvert et de la saison

\- Observations agricoles locales essentielles



\---



\## 7. Fusion et moteur de décision



\### 7.1 Implémentation

\- Script : `src/fusion/moteur\_decision.py`

\- Niveaux : Information / Vigilance / Risque élevé estimé / Données insuffisantes



\### 7.2 Résultat actuel

\- Niveau : \*\*Vigilance\*\*

\- Facteurs : surface d'eau 0,88 %, NDVI moyen 0,267

\- Confiance : moyenne (Flood + Drought)



\### 7.3 Fiche de synthèse

7 éléments obligatoires : facteurs, données manquantes, période, échelle, confiance, limites, action recommandée.



\---



\## 8. Architecture logicielle



| Composant | Technologie | Rôle |

|---|---|---|

| Ingestion | Python, pystac-client, planetary-computer | Téléchargement données |

| Traitement raster | rasterio, numpy | Calcul indicateurs |

| Modèles IA | scikit-learn | Random Forest |

| Orchestration | run\_all.py | Pipeline complet |

| Documentation | Markdown, Git | Traçabilité |



\*\*À venir\*\* : FastAPI, PostgreSQL/PostGIS, React, Leaflet.



\---



\## 9. Résultats reproductibles



Pour reproduire :

```powershell

python run\_all.py




\## 10. Limites générale 



- CHIRPS : mois futurs non encore publiés sur le miroir Digital Atlas (404)
- SPI non calculé sur moins de 6 mois (garde-fou volontaire)


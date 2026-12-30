\# Registre des données — SAHEL EYE AI



\*\*Projet\*\* : SAHEL EYE AI  

\*\*Cadre\*\* : Challenge Interuniversitaire IA — ACIAI 2027  

\*\*Branche\*\* : `docs/registre-donnees`  

\*\*Statut\*\* : Version initiale — vérifications en cours  

\*\*Date\*\* : 30 décembre 2026



\---



\## Avertissement



Ce registre documente les sources de données \*\*prévues\*\* pour le projet. Il ne contient encore \*\*aucune confirmation\*\* de téléchargement, \*\*aucune mesure\*\* et \*\*aucune analyse\*\*. Chaque ligne doit être mise à jour au fur et à mesure des vérifications.



\*\*Règle absolue\*\* : aucune donnée n'entre dans le pipeline sans être documentée ici (source, licence, date, version, transformation).



\---



\## 1. Tableau des sources



| ID | Source | Donnée | Usage prévu | Résolution | Période | Licence | Statut |

|---|---|---|---|---|---|---|---|

| S1 | Sentinel-1 / Copernicus | Radar SAR (bande C, VV/VH) | Détection surfaces d'eau | \~10 m | 2014–aujourd'hui | Copernicus (à vérifier) | À vérifier |

| S2 | Sentinel-2 / Copernicus | Multispectral (NIR, RED) | NDVI, occupation sols | 10 m / 20 m / 60 m | 2015–aujourd'hui | Copernicus (à vérifier) | À vérifier |

| S3 | NASA SMAP | Humidité des sols | Contexte stress hydrique | \~9–36 km | 2015–aujourd'hui | NASA (à vérifier) | À vérifier |

| S4 | CHIRPS v3 | Précipitations estimées | Anomalies et cumuls pluie | \~5,5 km | 1981–aujourd'hui | Ouvert (à vérifier) | À vérifier |

| S5 | ERA5-Land | Réanalyse météo, variables surface | Contexte climatique historique | \~9 km | 1950–aujourd'hui | Copernicus (à vérifier) | À vérifier |

| S6 | SRTM | Altitude et dérivés topographiques | Pente, dépression, exposition | 30 m / 90 m | 2000 | NASA (à vérifier) | À vérifier |

| S7 | OpenStreetMap | Routes, bâtiments, hydrographie | Exposition, contexte géo | Vectoriel | Temps réel contributif | ODbL | À vérifier |

| S8 | ESA WorldCover | Occupation du sol | Contexte de surface | 10 m | Millésimé (2020, 2021...) | ESA (à vérifier) | À vérifier |

| S9 | Observations locales | Photos, GPS, rapports | Validation terrain | Ponctuelle | À collecter | Consentement requis | À organiser |



\---



\## 2. Précautions associées à chaque source



| Source | Précautions |

|---|---|

| Sentinel-1 | Préraitement radar requis ; sols humides et zones urbaines peuvent créer des confusions ; eaux sous végétation difficiles à détecter |

| Sentinel-2 | Nuages et ombres à masquer ; résolution variable selon les bandes |

| NASA SMAP | Maille kilométrique grossière ; pas adaptée à une précision parcellaire |

| CHIRPS v3 | Résolution de plusieurs km ; vérifier version et disponibilité |

| ERA5-Land | Réanalyse, pas une mesure locale directe |

| SRTM | Vérifier qualité et résolution selon le produit |

| OpenStreetMap | Couverture inégale ; données contributives ; respecter ODbL |

| ESA WorldCover | Produit millésimé ; ne pas traiter comme observation temps réel |

| Observations locales | Consentement, vérification, protection des personnes ; signalements = indices, pas vérité terrain |

| CHIRPS v3 | Miroir Digital Atlas : mois publiés avec délai (404 sur mois futurs) ; résolution ~5,5 km ; pas mesure de station |



\---



\## 3. Statut de vérification à remplir



Pour chaque source, compléter les champs suivants au fur et à mesure :



\- \[ ] S1 Sentinel-1 : téléchargement test sur Garoua — date, scène, licence

\- \[ ] S2 Sentinel-2 : téléchargement test sur Garoua — date, scène, licence

\- \[ ] S3 SMAP : vérifier accès et résolution réelle sur la zone

\- \[ ] S4 CHIRPS v3 : vérifier version, accès, période disponible

\- \[ ] S5 ERA5-Land : vérifier accès et variables disponibles

\- \[ ] S6 SRTM : vérifier produit et résolution

\- \[ ] S7 OSM : extraire la zone via Overpass API

\- \[ ] S8 WorldCover : vérifier millésime disponible pour le Cameroun

\- \[ ] S9 Observations locales : identifier les sources et contacts



\---



\## 4. Transformations appliquées (à remplir)



| Date | Source | Transformation | Version | Documenté par |

|---|---|---|---|---|

| — | — | — | — | — |



\---



\## 5. Sources de vérité terrain



| Type | Source | Statut |

|---|---|---|

| Inondations historiques | Services techniques, ONG, presse | À identifier |

| Sécheresses historiques | Rapports agricoles, météo | À identifier |

| Observations citoyennes | Formulaire de signalement | À concevoir |



\---



\## 6. Limites connues



\- Aucune source n'a encore été téléchargée ni vérifiée.

\- Les licences doivent être confirmées avant tout usage.

\- Les observations locales ne sont pas encore organisées.

\- Ce registre sera mis à jour à chaque nouvelle source ou transformation.
| S10 | CHIRPS v3 (miroir Digital Atlas) | Précipitations mensuelles | Anomalies, SPI | ~5,5 km | 1981–aujourd'hui | Public (à vérifier) | ✅ Testé (5 mois) |

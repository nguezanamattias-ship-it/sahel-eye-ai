\# Note de cadrage — Phase 0



\*\*Projet\*\* : SAHEL EYE AI  

\*\*Cadre\*\* : Challenge Interuniversitaire IA — ACIAI 2027  

\*\*Branche\*\* : `docs/cadrage-phase0`  

\*\*Statut\*\* : Version de travail — à valider avec les acteurs locaux  

\*\*Date\*\* : 30 décembre 2026



\---



\## 1. Objet de la note



Cette note fixe le périmètre initial de la zone pilote et identifie les hypothèses à valider sur le terrain avant toute production de carte ou d'alerte. Elle ne contient \*\*aucun résultat\*\*, \*\*aucune mesure\*\* et \*\*aucune conclusion opérationnelle\*\*. Elle sert uniquement à cadrer la Phase 0 du projet.



\---



\## 2. Zone pilote proposée



| Élément | Valeur |

|---|---|

| Région | Nord Cameroun |

| Ville principale | Garoua |

| Périmètre initial | Garoua et environs |

| Statut du périmètre | \*\*À confirmer\*\* après vérification des données disponibles |

| Limite administrative | À vérifier (commune, département, région) |



\### Points à vérifier avant validation



\- \[ ] Polygone exact de la zone d'étude (limites administratives officielles)

\- \[ ] Disponibilité des images Sentinel-1 et Sentinel-2 sur la zone

\- \[ ] Disponibilité de CHIRPS, ERA5-Land, SMAP, SRTM sur la zone

\- \[ ] Existence de données locales (pluviomètres, rapports d'inondation)

\- \[ ] Possibilité d'obtenir des observations de terrain



\---



\## 3. Risques prioritaires ciblés



| Risque | Module associé | Statut |

|---|---|---|

| Inondations | FLOOD AI | Prioritaire |

| Sécheresses / stress hydrique agricole | DROUGHT AI | Prioritaire |



\### Ce que le MVP ne prétendra pas faire



\- Prédire une catastrophe avec certitude.

\- Donner une heure d'arrivée de crue.

\- Remplacer les services météorologiques, hydrologiques ou de sécurité civile.

\- Automatiser une décision d'évacuation.

\- Produire un niveau de risque sans données suffisantes.



\---



\## 4. Événements historiques à documenter



| Type | Date / période | Source à vérifier | Statut |

|---|---|---|---|

| Inondation | À rechercher | Services techniques, ONG, presse locale | À faire |

| Inondation | À rechercher | Rapports protection civile | À faire |

| Sécheresse | À rechercher | Rapports agricoles, météo | À faire |

| Sécheresse | À rechercher | Articles scientifiques, ONG | À faire |



\*\*Objectif\*\* : disposer d'au moins \*\*1 événement d'inondation documenté\*\* et \*\*1 période de sécheresse documentée\*\* comme cas d'étude de référence.



\---



\## 5. Utilisateurs cibles et décisions attendues



| Utilisateur | Décision attendue | Besoin prioritaire |

|---|---|---|

| Services techniques locaux | Prioriser les vérifications terrain | Carte synthétique |

| Organisations agricoles | Suivre les anomalies | Indicateurs de stress |

| Collectivités | Repérer les secteurs exposés | Cartographie des zones basses |

| ONG / chercheurs | Documenter les événements | Historique des analyses |

| Communautés locales | Recevoir des alertes compréhensibles | Alertes vérifiées |



\*\*Question clé\*\* : quelle décision concrète l'utilisateur prend-il avec la carte ? Si aucune décision n'est identifiée, la fonctionnalité n'entre pas dans le MVP.



\---



\## 6. Hypothèses à valider sur le terrain



1\. Quels événements d'inondation et de sécheresse sont documentés dans la zone pilote ?

2\. Quelles données locales existent et qui peut les partager ?

3\. Quels utilisateurs ont besoin de cartes, d'alertes ou de rapports ?

4\. Quelle fréquence de mise à jour est réellement utile et techniquement possible ?

5\. Comment éviter de générer des alertes qui provoqueraient une fausse sécurité ou une panique inutile ?



\---



\## 7. Sources de données à vérifier en priorité



| Source | Donnée | Statut de vérification |

|---|---|---|

| Sentinel-1 / Copernicus | Radar SAR | À vérifier |

| Sentinel-2 / Copernicus | Bandes multispectrales | À vérifier |

| NASA SMAP | Humidité des sols | À vérifier |

| CHIRPS v3 | Précipitations | À vérifier |

| ERA5-Land | Réanalyse météorologique | À vérifier |

| SRTM | Altitude et dérivés | À vérifier |

| OpenStreetMap | Routes, bâtiments, hydrographie | À vérifier |

| ESA WorldCover | Occupation du sol | À vérifier |

| Observations locales | Photos, GPS, rapports | À organiser |



\---



\## 8. Livrables attendus de la Phase 0



\- \[ ] Polygone de la zone pilote validé

\- \[ ] Liste d'événements historiques documentés

\- \[ ] Liste d'utilisateurs cibles et de leurs décisions

\- \[ ] Confirmation des sources de données disponibles

\- \[ ] Identification des gaps de données

\- \[ ] Version initiale du registre des données



\---



\## 9. Limites connues de cette note



\- Le périmètre exact reste \*\*à confirmer\*\*.

\- Les événements historiques ne sont \*\*pas encore documentés\*\* dans cette version.

\- Les utilisateurs cibles sont \*\*hypothétiques\*\* tant qu'ils n'ont pas été rencontrés.

\- Aucune donnée n'a encore été téléchargée ni analysée.



\---



\## 10. Prochaine étape



Passer à la \*\*Phase 1 — Socle technique et données\*\* :

1\. Télécharger un échantillon de chaque source sur la zone.

2\. Vérifier licences et disponibilité.

3\. Monter le pipeline d'ingestion.

4\. Produire les premières cartes réelles (NDVI, eau détectée).


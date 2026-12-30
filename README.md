\# SAHEL EYE AI



Système intelligent de surveillance et d'anticipation des risques environnementaux (inondations et sécheresses) dans la région du Nord Cameroun — zone pilote : Garoua et environs.



\*\*Cadre\*\* : Challenge Interuniversitaire IA — ACIAI 2027



\## Avertissement



Les données satellitaires et météorologiques ne sont pas versionnées dans ce dépôt.

Voir `docs/registre-donnees.md` pour les sources et licences.

Aucun résultat illustratif ne doit être présenté comme une mesure terrain.



\## Résultats obtenus



\### Sentinel-2 — NDVI (DROUGHT AI)

\- Scène : S2B\_33PUL\_20261226\_0\_L2A

\- Fichier : data/outputs/ndvi\_S2B\_33PUL\_20261226\_0\_L2A.tif

\- Commande : python src\\ingestion\\sentinel2.py



\### Sentinel-1 RTC — eau détectée (FLOOD AI)

\- Scène : S1C\_IW\_GRDH\_1SDV\_20261225T045510\_...\_rtc

\- Seuil VV : -17 dB

\- Résultat : 62 507 pixels d'eau (0,88 %)

\- Fichier : data/outputs/water\_S1C\_...\_rtc.tif

\- Commande : python src\\ingestion\\sentinel1.py



\### Fusion

\- Niveau : Vigilance

\- Fiche : data/outputs/fiche\_synthese.txt

\- Commande : python src\\fusion\\moteur\_decision.py



\### Random Forest FLOOD AI (v0.1)

\- Précision : 0,9890

\- Rappel : 0,9954

\- F1-score : 0,9921

\- Rapport : data/outputs/rapport\_random\_forest\_flood.txt

\- Commande : python src\\models\\flood\\random\_forest.py

\- Limites : pseudo-labels, pas de vérité terrain



\## Structure

\- docs/ — documentation et registres

\- src/ingestion/ — Sentinel-1, Sentinel-2

\- src/models/ — modèles FLOOD et DROUGHT

\- src/fusion/ — moteur de décision

\- data/ — non versionné



\## Installation

python -m venv venv

.\\venv\\Scripts\\Activate.ps1

pip install -r requirements.txt



\## Documentation

\- docs/note-cadrage-phase0.md

\- docs/registre-donnees.md

\- docs/registre-modeles.md

\- docs/journal-decisions.md


# Registre des modèles — SAHEL EYE AI

**Statut** : Version initiale — 1 modèle entraîné
**Date** : 30 décembre 2026

---

## Modèle 1 — Random Forest FLOOD AI (v0.1)

### Informations générales

| Champ | Valeur |
|---|---|
| Module | FLOOD AI |
| Type | Random Forest (classification binaire eau/non-eau) |
| Version | v0.1 — prototype |
| Date d'entraînement | 30 décembre 2026 |
| Fichier | src/models/flood/random_forest.py |

### Données d'entraînement

| Champ | Valeur |
|---|---|
| Source | Sentinel-1 RTC (Planetary Computer) |
| Scène train | S1D_IW_GRDH_1SDV_20261219T172040 (19/12/2026) |
| Scène test | S1C_IW_GRDH_1SDV_20261225T045510 (25/12/2026) |
| Variables | VV (dB), VH (dB) |
| Pixels train | 100 000 (dont 1 073 eau) |
| Pixels test | 100 000 (dont 1 079 eau) |
| Split | Temporel (19/12 → 25/12), pas aléatoire |

### Labels utilisés

**PSEUDO-LABELS** : les labels d'entraînement sont issus du seuillage VV < -17 dB. Ce ne sont pas des observations terrain validées.

### Métriques (sur scène de test)

| Métrique | Valeur |
|---|---|
| Précision | 0,9890 |
| Rappel | 0,9954 |
| F1-score | 0,9921 |
| Accuracy | ~1,00 |

Matrice de confusion :

    [[98909    12]
     [    5  1074]]

### Limites connues

- Pseudo-labels : le modèle reproduit le seuillage VV (-17 dB) avec des frontières plus lisses. Il n'a pas appris une vérité terrain indépendante.
- Pas de validation terrain : aucune observation locale n'a encore été intégrée.
- Deux scènes seulement : le split temporel est fait sur 6 jours d'écart (19/12 → 25/12), ce qui est court pour évaluer la robustesse saisonnière.
- Zones urbaines et sols humides : peuvent créer des confusions.
- Résolution sous-échantillonnée : facteur 20 pour limiter la mémoire (perte de détail fin).

### Conditions d'usage

- Le modèle est un prototype de pipeline ML — il démontre la faisabilité technique, pas une performance opérationnelle.
- Ne pas présenter les métriques comme une preuve de performance terrain.
- Toute utilisation opérationnelle nécessite : vérité terrain validée, période plus longue, validation par spécialistes locaux.

### Prochaines étapes

- [ ] Intégrer des observations terrain comme labels de vérité
- [ ] Étendre le split temporel sur plusieurs mois
- [ ] Ajouter des variables explicatives (altitude, pente, distance hydrographique)
- [ ] Comparer avec XGBoost
- [ ] Valider les seuils avec spécialistes locaux

---

## Modèles prévus (non encore entraînés)

| Module | Modèle | Rôle | Statut |
|---|---|---|---|
| FLOOD AI | Seuils/règles radar | Première preuve de concept | Fait (dans sentinel1.py) |
| FLOOD AI | Random Forest | Classification de référence | Fait (v0.1) |
| FLOOD AI | XGBoost | Comparaison | À entraîner |
| FLOOD AI | U-Net | Segmentation (si labels suffisants) | Non planifié |
| DROUGHT AI | Règles d'anomalie + SPI | Suivi sécheresse | À entraîner |
| DROUGHT AI | Random Forest | Classification stress | À entraîner |

---

## Règles

- Aucun modèle n'entre dans le MVP sans protocole d'évaluation documenté.
- Chaque modèle doit avoir : version, données d'entraînement, métriques, limites, conditions d'usage.
- Les résultats non mesurés ne sont pas présentés comme terrain.
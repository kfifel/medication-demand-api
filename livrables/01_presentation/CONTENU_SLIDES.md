# Contenu des slides — Présentation PPTX

Copier chaque section dans une slide PowerPoint.

---

## Slide 1 — Titre

**Medication Demand Prediction and Restocking Recommendation API**

Prédiction de la demande médicamenteuse et recommandations de réapprovisionnement

- Master IT — April 2025–2026
- Khalid FIFEL
- Zainab FATHI

---

## Slide 2 — Contexte

**Le problème**

- Gestion d'inventaire critique dans les pharmacies
- Mauvaise anticipation → ruptures de stock ou surstockage
- Ventes manquées, coûts élevés, impact sur les patients

**Notre approche**

- Analyser ventes, achats et niveaux de stock historiques
- Prédire la demande future par médicament
- Recommander quoi réapprovisionner et avec quelle priorité

---

## Slide 3 — Objectifs

1. Étudier le problème de forecast et gestion de stock (domaine pharmaceutique)
2. Préparer et structurer les données historiques
3. Développer modèles de prédiction et de recommandation
4. Générer des recommandations structurées pour l'inventaire
5. Exposer le système via une **API REST** intégrable

---

## Slide 4 — Données

| Source | Contenu |
|--------|---------|
| `sales.csv` | Ventes quotidiennes par produit |
| `purchases.csv` | Achats / réapprovisionnements |
| `stock.csv` | Stock actuel, seuil de réappro, délai |
| `products.csv` | Catalogue (15 médicaments) |

- **15 produits** (analgesiques, antibiotiques, cardiologie, etc.)
- **365 jours** d'historique (2024)
- Données synthétiques avec saisonnalité et tendances

---

## Slide 5 — Exploration des données

- **5 475** enregistrements de ventes
- **405** achats
- Catégories : Analgesic, Antibiotic, Cardiovascular, Diabetes, etc.
- Produits à faible stock identifiés via seuils de réapprovisionnement
- Demande moyenne quotidienne variable par produit (8–50 unités/jour)

*(Insérer graphique ou tableau si disponible)*

---

## Slide 6 — Méthodologie — Forecasting

1. Agrégation des ventes → **demande quotidienne** par produit
2. **Features** : lags (1, 7, 14, 30 j), moyennes mobiles (7, 30 j), jour/mois
3. **Modèle** : Gradient Boosting Regressor (scikit-learn)
4. **Prédiction** : horizon 1–90 jours, pas itératif

---

## Slide 7 — Méthodologie — Recommandations

Comparaison **stock actuel** vs **demande prédite**

| Priorité | Condition |
|----------|-----------|
| Critical | Stock nul ou rupture avant délai fournisseur |
| High | Rupture dans 2× délai |
| Medium | Stock < seuil de réappro |
| Low | Stock < 30 jours de couverture |

**Quantité recommandée** = demande prédite + stock de sécurité − stock actuel

---

## Slide 8 — Architecture

```
Données CSV  →  Pipeline ML  →  API FastAPI
(sales,       (Forecaster +     (/predict,
 stock,        Recommender)      /recommendations,
 purchases)                      /inventory/health)
```

- Python 3.10+, FastAPI, scikit-learn, pandas
- Modèle sauvegardé : `models/demand_forecaster.joblib`

---

## Slide 9 — API REST

| Endpoint | Description |
|----------|-------------|
| `GET /health` | État du service |
| `GET /products` | Liste des médicaments |
| `GET /predict/{id}` | Prédiction de demande |
| `GET /recommendations` | Recommandations priorisées |
| `GET /inventory/health` | Tableau de bord inventaire |
| `POST /model/train` | Réentraînement |

Documentation interactive : `/docs` (Swagger UI)

---

## Slide 10 — Évaluation expérimentale

**Métriques d'entraînement**

- MAE : **2.62** unités/jour
- RMSE : **3.46**
- 5 025 échantillons d'entraînement, 15 produits

**Tests API** : 9/9 passés (pytest)

**Validation fonctionnelle** : recommandations cohérentes avec stocks faibles et prévisions

---

## Slide 11 — Démo

*(Screenshots : Swagger UI, réponse `/predict/MED001`, `/recommendations`)*

1. Installation et entraînement
2. Lancement `uvicorn`
3. Prédiction Paracetamol (MED001)
4. Liste des réapprovisionnements critiques

---

## Slide 12 — Conclusion

**Réalisations**

- Service API complet pour prédiction et décision d'inventaire
- Modèle ML avec features temporelles
- Recommandations priorisées et actionnables

**Perspectives**

- Données réelles de pharmacie
- Modèles avancés (Prophet, LSTM)
- Authentification API, dashboard web

---

## Slide 13 — Références

- scikit-learn — Gradient Boosting
- FastAPI — framework API
- Concepts : safety stock, reorder point, lead time
- Cours Master IT — Machine Learning Project #3

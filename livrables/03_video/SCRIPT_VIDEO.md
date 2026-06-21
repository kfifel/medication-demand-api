# Script vidéo — ≤ 7 minutes

| Section | Durée | Cumul |
|---------|-------|-------|
| Introduction | 0:45 | 0:45 |
| Architecture | 0:45 | 1:30 |
| Setup environnement | 1:00 | 2:30 |
| Tests | 0:30 | 3:00 |
| Démo API | 2:30 | 5:30 |
| Résultats | 1:00 | 6:30 |
| Conclusion | 0:30 | 7:00 |

---

## [0:00 – 0:45] Introduction

> Bonjour. Je présente le projet numéro 3 : **Medication Demand Prediction and Restocking Recommendation API**.
>
> Dans les pharmacies, une mauvaise anticipation de la demande peut provoquer des ruptures de stock ou du surstockage. Notre objectif est de prédire la demande future de médicaments et de générer des recommandations de réapprovisionnement priorisées, le tout exposé via une API REST intégrable dans d'autres systèmes.

---

## [0:45 – 1:30] Architecture

> Le système utilise des données historiques : ventes, achats et niveaux de stock sur 15 médicaments et 365 jours.
>
> Un modèle Gradient Boosting prédit la demande quotidienne avec des features temporelles — lags et moyennes mobiles.
>
> Un module de recommandation compare les prévisions au stock actuel et assigne une priorité : critical, high, medium ou low.
>
> Le tout est servi par une API FastAPI avec documentation Swagger.

*(Option : montrer le schéma dans README ou une slide)*

---

## [1:30 – 2:30] Configuration de l'environnement

> Je montre maintenant le setup.

**Terminal — montrer :**

```powershell
cd project
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts\generate_sample_data.py
python scripts\train_model.py
```

> Les données sont générées : plus de 5 000 ventes sur un an.
> L'entraînement affiche un MAE d'environ 2,6 et un RMSE de 3,5.

---

## [2:30 – 3:00] Tests

```powershell
pytest tests\ -v
```

> Les 9 tests API passent : health, produits, prédiction, recommandations et santé de l'inventaire.

---

## [3:00 – 5:30] Démo API

```powershell
uvicorn src.api.main:app --reload --port 8000
```

**Navigateur — http://localhost:8000/docs**

1. **GET /health** — « Le service est healthy et le modèle est chargé. »
2. **GET /data/summary** — « 15 produits, plage de dates, volume de ventes. »
3. **GET /products** — « Liste des médicaments avec stock actuel. »
4. **GET /predict/MED001** — « Prédiction sur 30 jours pour le Paracetamol. »
5. **GET /recommendations** — « Produits à réapprovisionner avec priorité et quantité suggérée. »
6. **GET /inventory/health** — « Vue globale : produits sains vs à réapprovisionner. »

---

## [5:30 – 6:30] Résultats

> En résumé : MAE 2,62, RMSE 3,46 sur 15 produits.
> L'API fournit des prévisions et des recommandations actionnables en temps réel.
> Le code et le README sont sur GitHub — lien affiché à l'écran.

---

## [6:30 – 7:00] Conclusion

> Ce projet combine analyse de données, machine learning et développement orienté services pour un cas réel de gestion d'inventaire pharmaceutique.
>
> Merci pour votre attention.

---

## Checklist avant enregistrement

- [ ] Terminal et navigateur prêts
- [ ] API non déjà lancée (pour montrer uvicorn)
- [ ] Modèle déjà entraîné
- [ ] Micro fonctionnel
- [ ] Chronomètre visible ou script respecté

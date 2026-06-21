# Livrable 2 — Dépôt GitHub (code + README)

Le **code source** et le **README technique** sont à la **racine** du projet, pas dans ce sous-dossier.

## Emplacement du code

```
project/                    ← Racine du dépôt Git
├── README.md               ← Documentation + setup (EXIGÉ)
├── requirements.txt
├── src/
│   ├── api/main.py         ← Service FastAPI
│   ├── forecaster.py       ← Modèle de prédiction
│   ├── recommender.py      ← Recommandations
│   └── data_loader.py
├── scripts/
│   ├── generate_sample_data.py
│   └── train_model.py
├── data/                   ← Données CSV
├── tests/test_api.py
└── livrables/              ← Ce dossier (supports de remise)
```

## README technique

Le fichier `README.md` à la racine contient :

- Description du projet
- Structure du code
- Installation (`venv`, `pip install`)
- Génération des données et entraînement
- Lancement de l'API
- Table des endpoints
- Exécution des tests

## Voir aussi

`CHECKLIST.md` — étapes pour publier sur GitHub

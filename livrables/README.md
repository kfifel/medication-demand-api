# Livrables — Project #3

**Medication Demand Prediction and Restocking Recommendation API**

Master IT — April 2025–2026  
Developed by: Khalid FIFEL and Zainab FATHI

---

## Structure des livrables

```
livrables/
├── README.md                    ← Ce fichier (index des livrables)
├── SOUMISSION.md                ← Liens Google Drive + GitHub à remplir avant remise
│
├── 01_presentation/             ← Livrable 1 : PPTX
│   ├── README.md
│   ├── CONTENU_SLIDES.md        ← Texte des slides (copier dans PowerPoint)
│   └── presentation.pptx        ← À créer et uploader sur Google Drive
│
├── 02_repository/               ← Livrable 2 : Code source (racine du projet)
│   ├── README.md                ← Checklist repo GitHub + README
│   └── CHECKLIST.md
│
└── 03_video/                    ← Livrable 3 : Vidéo (≤ 7 min)
    ├── README.md
    ├── SCRIPT_VIDEO.md          ← Script minute par minute
    └── screenshots/             ← Captures pour la présentation / la vidéo
```

## Correspondance avec les exigences

| Exigence | Emplacement | Action |
|----------|-------------|--------|
| Lien Google Drive — PPTX | `01_presentation/` | Créer `presentation.pptx`, upload Drive, lien dans `SOUMISSION.md` |
| Lien GitHub — code + README | Racine `project/` | Push sur GitHub, lien dans `SOUMISSION.md` |
| Lien Google Drive — vidéo | `03_video/` | Enregistrer ≤ 7 min, upload Drive, lien dans `SOUMISSION.md` |

## Code source (hors dossier livrables)

Le code exécutable se trouve à la **racine** du projet (convention GitHub) :

```
project/
├── src/              # API + modèles ML
├── scripts/          # Génération données + entraînement
├── data/             # Données historiques
├── tests/            # Tests API
├── requirements.txt
└── README.md         # Documentation technique (livrable 2)
```

## Ordre de travail recommandé

1. Vérifier que le code et les tests passent (`pytest tests/ -v`)
2. Compléter la présentation (`01_presentation/CONTENU_SLIDES.md`)
3. Pousser le repo GitHub (`02_repository/CHECKLIST.md`)
4. Enregistrer la vidéo (`03_video/SCRIPT_VIDEO.md`)
5. Remplir `SOUMISSION.md` avec les 3 liens

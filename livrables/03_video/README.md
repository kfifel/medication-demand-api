# Livrable 3 — Vidéo de présentation (≤ 7 minutes)

## Fichier à produire

| Fichier | Description |
|---------|-------------|
| `demo_presentation.mp4` | Vidéo complète (max 7 min) |

## Contenu obligatoire

1. Explication du projet
2. Configuration de l'environnement (setup)
3. Démonstration de l'API

## Script

Suivre `SCRIPT_VIDEO.md` (timing ~6 min 30 s).

## Captures d'écran

Placer les screenshots dans `screenshots/` pour la vidéo et la PPTX :

- `swagger_home.png` — Page `/docs`
- `predict_med001.png` — Résultat `/predict/MED001`
- `recommendations.png` — `/recommendations`
- `inventory_health.png` — `/inventory/health`
- `pytest_results.png` — Terminal avec tests passés

## Enregistrement

- OBS Studio, Zoom, ou Windows Game Bar (Win + G)
- Montrer terminal + navigateur côte à côte si possible

## Upload Google Drive

1. Enregistrer la vidéo ici : `livrables/03_video/demo_presentation.mp4`
2. Upload sur Google Drive
3. Partage → **Toute personne disposant du lien**
4. Lien dans `../SOUMISSION.md`

## Commandes pour la démo (à lancer avant l'enregistrement)

```powershell
cd c:\Users\kfifel\Documents\Master\S2\ML\project
venv\Scripts\activate
uvicorn src.api.main:app --reload --port 8000
```

Navigateur : http://localhost:8000/docs

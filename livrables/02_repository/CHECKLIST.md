# Checklist — Publication GitHub (Livrable 2)

## Avant le push

- [ ] `pytest tests/ -v` → tous les tests passent
- [ ] `README.md` à la racine est complet
- [ ] `requirements.txt` à jour
- [ ] Pas de secrets dans le code (`.env`, mots de passe)
- [ ] `venv/` et `__pycache__/` ignorés par `.gitignore`

## Créer le dépôt GitHub

1. Aller sur https://github.com/new
2. Nom : `medication-demand-api` (ou autre)
3. Public
4. Ne pas ajouter README (déjà présent localement)

## Commandes (PowerShell)

```powershell
cd c:\Users\kfifel\Documents\Master\S2\ML\project

# Si pas encore initialisé
git init
git add .
git commit -m "Medication demand prediction and restocking API"

# Lier et pousser
git remote add origin https://github.com/VOTRE_USERNAME/medication-demand-api.git
git branch -M main
git push -u origin main
```

## Après le push

- [ ] Vérifier que le README s'affiche sur GitHub
- [ ] Vérifier que `src/`, `tests/`, `scripts/` sont visibles
- [ ] Copier l'URL du repo dans `livrables/SOUMISSION.md`

## URL type

```
https://github.com/VOTRE_USERNAME/medication-demand-api
```

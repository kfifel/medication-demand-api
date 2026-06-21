"""Generate presentation.pptx for Livrable 1."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

OUTPUT = Path(__file__).resolve().parent.parent / "livrables" / "01_presentation" / "presentation.pptx"

TITLE_COLOR = RGBColor(0x1A, 0x47, 0x7A)
ACCENT_COLOR = RGBColor(0x2E, 0x86, 0xAB)
BODY_COLOR = RGBColor(0x33, 0x33, 0x33)


def set_slide_title(slide, text: str):
    if slide.shapes.title:
        slide.shapes.title.text = text
        for p in slide.shapes.title.text_frame.paragraphs:
            p.font.size = Pt(28)
            p.font.bold = True
            p.font.color.rgb = TITLE_COLOR


def add_bullets(slide, items: list[str], left=0.8, top=1.6, width=8.5, height=5.0):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(18)
        p.font.color.rgb = BODY_COLOR
        p.space_after = Pt(8)
        p.level = 0


def add_section_bullets(slide, sections: list[tuple[str, list[str]]]):
    box = slide.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(8.5), Inches(5.2))
    tf = box.text_frame
    tf.word_wrap = True
    first = True
    for heading, bullets in sections:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.text = heading
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = ACCENT_COLOR
        p.space_after = Pt(6)
        for bullet in bullets:
            bp = tf.add_paragraph()
            bp.text = bullet
            bp.font.size = Pt(17)
            bp.font.color.rgb = BODY_COLOR
            bp.level = 1
            bp.space_after = Pt(4)


def add_table_slide(slide, headers: list[str], rows: list[list[str]]):
    rows_count = len(rows) + 1
    cols_count = len(headers)
    table = slide.shapes.add_table(rows_count, cols_count, Inches(0.8), Inches(1.6), Inches(8.5), Inches(0.4 * rows_count)).table
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        for p in cell.text_frame.paragraphs:
            p.font.bold = True
            p.font.size = Pt(14)
            p.font.color.rgb = TITLE_COLOR
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(13)


def build():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1 — Title
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Medication Demand Prediction and Restocking Recommendation API"
    subtitle = slide.placeholders[1]
    subtitle.text = (
        "Prédiction de la demande médicamenteuse et recommandations de réapprovisionnement\n\n"
        "Master IT — April 2025–2026\n"
        "Khalid FIFEL\n"
        "Zainab FATHI"
    )
    for p in subtitle.text_frame.paragraphs:
        p.font.size = Pt(16)
        p.font.color.rgb = BODY_COLOR

    # Slide 2 — Contexte
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Contexte")
    add_section_bullets(
        slide,
        [
            ("Le problème", [
                "Gestion d'inventaire critique dans les pharmacies",
                "Mauvaise anticipation → ruptures de stock ou surstockage",
                "Ventes manquées, coûts élevés, impact sur les patients",
            ]),
            ("Notre approche", [
                "Analyser ventes, achats et niveaux de stock historiques",
                "Prédire la demande future par médicament",
                "Recommander quoi réapprovisionner et avec quelle priorité",
            ]),
        ],
    )

    # Slide 3 — Objectifs
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Objectifs")
    add_bullets(
        slide,
        [
            "Étudier le forecast et la gestion de stock (domaine pharmaceutique)",
            "Préparer et structurer les données historiques",
            "Développer modèles de prédiction et de recommandation",
            "Générer des recommandations structurées pour l'inventaire",
            "Exposer le système via une API REST intégrable",
        ],
    )

    # Slide 4 — Données
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Données")
    add_table_slide(
        slide,
        ["Source", "Contenu"],
        [
            ["sales.csv", "Ventes quotidiennes par produit"],
            ["purchases.csv", "Achats / réapprovisionnements"],
            ["stock.csv", "Stock actuel, seuil, délai"],
            ["products.csv", "Catalogue (15 médicaments)"],
        ],
    )
    add_bullets(
        slide,
        [
            "15 produits — analgesiques, antibiotiques, cardiologie, etc.",
            "365 jours d'historique (2024)",
            "Données synthétiques avec saisonnalité et tendances",
        ],
        top=4.2,
        height=2.5,
    )

    # Slide 5 — Exploration
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Exploration des données")
    add_bullets(
        slide,
        [
            "5 475 enregistrements de ventes",
            "405 achats",
            "Catégories : Analgesic, Antibiotic, Cardiovascular, Diabetes, etc.",
            "Produits à faible stock via seuils de réapprovisionnement",
            "Demande moyenne quotidienne : 8–50 unités/jour par produit",
        ],
    )

    # Slide 6 — Forecasting
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Méthodologie — Forecasting")
    add_bullets(
        slide,
        [
            "Agrégation des ventes → demande quotidienne par produit",
            "Features : lags (1, 7, 14, 30 j), moyennes mobiles (7, 30 j), jour/mois",
            "Modèle : Gradient Boosting Regressor (scikit-learn)",
            "Prédiction : horizon 1–90 jours, pas itératif",
        ],
    )

    # Slide 7 — Recommandations
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Méthodologie — Recommandations")
    add_table_slide(
        slide,
        ["Priorité", "Condition"],
        [
            ["Critical", "Stock nul ou rupture avant délai fournisseur"],
            ["High", "Rupture dans 2× délai"],
            ["Medium", "Stock < seuil de réappro"],
            ["Low", "Stock < 30 jours de couverture"],
        ],
    )
    box = slide.shapes.add_textbox(Inches(0.8), Inches(4.5), Inches(8.5), Inches(1.5))
    p = box.text_frame.paragraphs[0]
    p.text = "Quantité recommandée = demande prédite + stock de sécurité − stock actuel"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT_COLOR

    # Slide 8 — Architecture
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Architecture")
    box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(8.5), Inches(3.5))
    tf = box.text_frame
    lines = [
        "Données CSV  →  Pipeline ML  →  API FastAPI",
        "(sales, stock, purchases)  (Forecaster + Recommender)  (/predict, /recommendations)",
        "",
        "Python 3.10+, FastAPI, scikit-learn, pandas",
        "Modèle : models/demand_forecaster.joblib",
    ]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(18)
        p.font.color.rgb = BODY_COLOR
        p.alignment = PP_ALIGN.CENTER if i < 3 else PP_ALIGN.LEFT

    # Slide 9 — API
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "API REST")
    add_table_slide(
        slide,
        ["Endpoint", "Description"],
        [
            ["GET /health", "État du service"],
            ["GET /products", "Liste des médicaments"],
            ["GET /predict/{id}", "Prédiction de demande"],
            ["GET /recommendations", "Recommandations priorisées"],
            ["GET /inventory/health", "Tableau de bord inventaire"],
            ["POST /model/train", "Réentraînement"],
        ],
    )
    box = slide.shapes.add_textbox(Inches(0.8), Inches(5.5), Inches(8.5), Inches(0.8))
    p = box.text_frame.paragraphs[0]
    p.text = "Documentation interactive : /docs (Swagger UI)"
    p.font.size = Pt(14)
    p.font.color.rgb = ACCENT_COLOR

    # Slide 10 — Évaluation
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Évaluation expérimentale")
    add_section_bullets(
        slide,
        [
            ("Métriques d'entraînement", [
                "MAE : 2.62 unités/jour",
                "RMSE : 3.46",
                "5 025 échantillons, 15 produits",
            ]),
            ("Validation", [
                "Tests API : 9/9 passés (pytest)",
                "Recommandations cohérentes avec stocks faibles et prévisions",
            ]),
        ],
    )

    # Slide 11 — Démo
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Démo")
    add_bullets(
        slide,
        [
            "Installation et entraînement (pip, generate_sample_data, train_model)",
            "Lancement : uvicorn src.api.main:app --reload",
            "Prédiction Paracetamol (MED001) — GET /predict/MED001",
            "Recommandations critiques — GET /recommendations",
            "Ajouter screenshots depuis livrables/03_video/screenshots/",
        ],
    )

    # Slide 12 — Conclusion
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Conclusion")
    add_section_bullets(
        slide,
        [
            ("Réalisations", [
                "Service API complet pour prédiction et décision d'inventaire",
                "Modèle ML avec features temporelles",
                "Recommandations priorisées et actionnables",
            ]),
            ("Perspectives", [
                "Données réelles de pharmacie",
                "Modèles avancés (Prophet, LSTM)",
                "Authentification API, dashboard web",
            ]),
        ],
    )

    # Slide 13 — Références
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    set_slide_title(slide, "Références")
    add_bullets(
        slide,
        [
            "scikit-learn — Gradient Boosting",
            "FastAPI — framework API",
            "Concepts : safety stock, reorder point, lead time",
            "Master IT — Machine Learning Project #3",
        ],
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    print(f"Presentation saved: {OUTPUT}")


if __name__ == "__main__":
    build()

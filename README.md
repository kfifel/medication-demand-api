# Medication Demand Prediction and Restocking Recommendation API

A predictive service for pharmacy inventory management that forecasts medication demand and generates prioritized restocking recommendations. Built as part of the Master IT program (2025-2026).

**Developed by:** Khalid FIFEL and Zainab FATHI

## Overview

Pharmaceutical inventory management requires accurate demand anticipation to avoid stockouts and overstocking. This project implements:

- **Demand forecasting** using Gradient Boosting on historical sales with lag and rolling features
- **Restocking recommendations** with priority levels (critical, high, medium, low)
- **REST API** (FastAPI) for integration with external pharmacy information systems

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Historical     │     │  ML Pipeline     │     │  FastAPI Service    │
│  Data (CSV)     │────▶│  Forecaster +    │────▶│  Prediction &       │
│  sales, stock,  │     │  Recommender     │     │  Recommendation API │
│  purchases      │     │                  │     │                     │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
```

## Deliverables (livrables)

Submission materials are organized in `livrables/`:

| Folder | Deliverable |
|--------|-------------|
| `livrables/01_presentation/` | PPTX presentation (+ slide content) |
| `livrables/02_repository/` | GitHub checklist (code lives at project root) |
| `livrables/03_video/` | Video script + screenshots |
| `livrables/SOUMISSION.md` | Google Drive + GitHub links to submit |

## Project Structure

```
project/
├── data/                    # Historical data (generated)
│   ├── products.csv
│   ├── sales.csv
│   ├── purchases.csv
│   └── stock.csv
├── models/                  # Trained model artifacts
├── scripts/
│   ├── generate_sample_data.py
│   └── train_model.py
├── src/
│   ├── api/
│   │   ├── main.py          # FastAPI application
│   │   └── schemas.py       # Request/response models
│   ├── config.py
│   ├── data_loader.py       # Data loading and features
│   ├── forecaster.py        # Demand forecasting model
│   └── recommender.py       # Restocking recommendations
├── tests/
│   └── test_api.py
├── requirements.txt
└── README.md
```

## Development Environment Setup

### Prerequisites

- Python 3.10 or higher
- pip

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd project

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/macOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Generate Sample Data

The project includes a synthetic data generator that simulates 15 medications with seasonal patterns, trends, and weekly variations over 365 days.

```bash
python scripts/generate_sample_data.py
```

### Train the Model

```bash
python scripts/train_model.py
```

Expected output:
```
Training metrics:
  mae: ~5-8
  rmse: ~7-12
  training_samples: ~5000+
  products: 15
```

### Run the API

```bash
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000/docs** for the interactive Swagger UI.

### Run Tests

```bash
pytest tests/ -v
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Service health and model status |
| `/data/summary` | GET | Dataset summary statistics |
| `/products` | GET | List all medications with stock info |
| `/products/{id}` | GET | Get single product details |
| `/model/train` | POST | Retrain the forecasting model |
| `/predict/{id}` | GET | Forecast demand for one product |
| `/predict/all` | GET | Forecast demand for all products |
| `/recommendations` | GET | Prioritized restocking recommendations |
| `/inventory/health` | GET | Overall inventory health dashboard |

### Example Requests

**Health check:**
```bash
curl http://localhost:8000/health
```

**Predict demand for Paracetamol (30 days):**
```bash
curl "http://localhost:8000/predict/MED001?horizon_days=30"
```

**Get restocking recommendations:**
```bash
curl "http://localhost:8000/recommendations"
```

**Filter critical items only:**
```bash
curl "http://localhost:8000/recommendations?priority=critical"
```

**Inventory health overview:**
```bash
curl http://localhost:8000/inventory/health
```

## Methodology

### Demand Forecasting

1. **Data aggregation:** Daily sales are aggregated per product from transaction records
2. **Feature engineering:** Lag features (1, 7, 14, 30 days), rolling means, day-of-week/month seasonality
3. **Model:** Gradient Boosting Regressor (scikit-learn) trained on historical demand
4. **Prediction:** Iterative multi-step forecasting for 1–90 day horizons

### Restocking Recommendations

Recommendations combine forecasted demand with current stock levels:

| Priority | Condition |
|----------|-----------|
| **Critical** | Stock depleted or stockout within lead time |
| **High** | Stockout within 2× lead time |
| **Medium** | Stock below reorder point |
| **Low** | Stock sufficient for < 30 days |

Order quantity = predicted demand + safety stock − current stock

Safety stock = average daily demand × lead time × safety factor (1.5)

## Experimental Evaluation

On synthetic pharmacy data (15 products, 365 days):

- **MAE:** ~5–8 units per day (model-dependent)
- **Coverage:** All 15 products with distinct demand patterns
- **Recommendation accuracy:** Prioritization aligns with stock levels and forecasted consumption

## Technologies

- **Python 3.10+**
- **FastAPI** — REST API framework
- **scikit-learn** — Gradient Boosting forecaster
- **pandas / numpy** — Data processing
- **pytest** — API testing
- **uvicorn** — ASGI server

## Authors

Khalid FIFEL and Zainab FATHI

Master IT — Machine Learning Project #3  
April 2025 – June 2026

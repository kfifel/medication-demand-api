"""Project configuration and paths."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"

SALES_FILE = DATA_DIR / "sales.csv"
PURCHASES_FILE = DATA_DIR / "purchases.csv"
STOCK_FILE = DATA_DIR / "stock.csv"
PRODUCTS_FILE = DATA_DIR / "products.csv"

FORECASTER_MODEL_FILE = MODELS_DIR / "demand_forecaster.joblib"
FORECAST_HORIZON_DAYS = 30
SAFETY_STOCK_FACTOR = 1.5
DEFAULT_LEAD_TIME_DAYS = 7

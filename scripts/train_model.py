"""Train the demand forecasting model."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATA_DIR, FORECASTER_MODEL_FILE
from src.data_loader import load_sales
from src.forecaster import DemandForecaster


def main():
    if not (DATA_DIR / "sales.csv").exists():
        print("Data not found. Run: python scripts/generate_sample_data.py")
        sys.exit(1)

    print("Loading sales data...")
    sales = load_sales()
    print(f"  {len(sales)} sales records loaded")

    print("Training demand forecaster...")
    forecaster = DemandForecaster()
    metrics = forecaster.train(sales)

    print("Training metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")

    forecaster.save()
    print(f"Model saved to {FORECASTER_MODEL_FILE}")


if __name__ == "__main__":
    main()

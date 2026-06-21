"""Generate synthetic pharmacy inventory data for demonstration."""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

PRODUCTS = [
    {"product_id": "MED001", "name": "Paracetamol 500mg", "category": "Analgesic", "unit_price": 2.50},
    {"product_id": "MED002", "name": "Ibuprofen 400mg", "category": "Analgesic", "unit_price": 3.20},
    {"product_id": "MED003", "name": "Amoxicillin 500mg", "category": "Antibiotic", "unit_price": 8.75},
    {"product_id": "MED004", "name": "Omeprazole 20mg", "category": "Gastrointestinal", "unit_price": 5.40},
    {"product_id": "MED005", "name": "Metformin 850mg", "category": "Diabetes", "unit_price": 4.10},
    {"product_id": "MED006", "name": "Atorvastatin 20mg", "category": "Cardiovascular", "unit_price": 12.30},
    {"product_id": "MED007", "name": "Salbutamol Inhaler", "category": "Respiratory", "unit_price": 15.80},
    {"product_id": "MED008", "name": "Cetirizine 10mg", "category": "Antihistamine", "unit_price": 3.90},
    {"product_id": "MED009", "name": "Aspirin 100mg", "category": "Cardiovascular", "unit_price": 1.80},
    {"product_id": "MED010", "name": "Vitamin D3 1000IU", "category": "Supplement", "unit_price": 6.50},
    {"product_id": "MED011", "name": "Losartan 50mg", "category": "Cardiovascular", "unit_price": 9.20},
    {"product_id": "MED012", "name": "Azithromycin 250mg", "category": "Antibiotic", "unit_price": 11.50},
    {"product_id": "MED013", "name": "Insulin Glargine", "category": "Diabetes", "unit_price": 45.00},
    {"product_id": "MED014", "name": "Hydrocortisone Cream", "category": "Dermatology", "unit_price": 7.25},
    {"product_id": "MED015", "name": "Multivitamin Complex", "category": "Supplement", "unit_price": 8.00},
]

BASE_DEMAND = {
    "MED001": 45, "MED002": 35, "MED003": 20, "MED004": 28, "MED005": 32,
    "MED006": 18, "MED007": 15, "MED008": 40, "MED009": 50, "MED010": 25,
    "MED011": 22, "MED012": 12, "MED013": 8, "MED014": 18, "MED015": 30,
}

TREND = {
    "MED001": 0.02, "MED002": 0.01, "MED003": -0.01, "MED004": 0.03, "MED005": 0.05,
    "MED006": 0.02, "MED007": 0.01, "MED008": 0.0, "MED009": -0.02, "MED010": 0.04,
    "MED011": 0.03, "MED012": -0.02, "MED013": 0.06, "MED014": 0.01, "MED015": 0.02,
}

SAFETY_STOCK_FACTOR = 1.5


def generate_data(output_dir: Path, days: int = 365) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    start_date = datetime(2024, 1, 1)

    products_df = pd.DataFrame(PRODUCTS)
    products_df.to_csv(output_dir / "products.csv", index=False)

    sales_rows = []
    purchase_rows = []

    for product in PRODUCTS:
        pid = product["product_id"]
        base = BASE_DEMAND[pid]
        trend = TREND[pid]

        for day_offset in range(days):
            date = start_date + timedelta(days=day_offset)
            week_factor = 1.0 + 0.15 * np.sin(2 * np.pi * day_offset / 7)
            month_factor = 1.0 + 0.1 * np.sin(2 * np.pi * day_offset / 30)
            trend_factor = 1.0 + trend * (day_offset / days)
            noise = rng.normal(1.0, 0.15)
            quantity = max(0, int(base * week_factor * month_factor * trend_factor * noise))

            if quantity > 0:
                sales_rows.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "product_id": pid,
                    "quantity": quantity,
                    "unit_price": product["unit_price"],
                })

            if day_offset % 14 == 0:
                purchase_qty = max(50, int(base * 14 * 1.2))
                purchase_rows.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "product_id": pid,
                    "quantity": purchase_qty,
                    "unit_cost": product["unit_price"] * 0.7,
                })

    sales_df = pd.DataFrame(sales_rows)
    purchases_df = pd.DataFrame(purchase_rows)

  # Compute stock levels from purchases minus cumulative sales
    stock_rows = []
    for product in PRODUCTS:
        pid = product["product_id"]
        total_purchased = purchases_df[purchases_df["product_id"] == pid]["quantity"].sum()
        total_sold = sales_df[sales_df["product_id"] == pid]["quantity"].sum()
        current_stock = max(0, int(total_purchased - total_sold))
        avg_daily_sales = sales_df[sales_df["product_id"] == pid]["quantity"].mean()
        reorder_point = int(avg_daily_sales * 7 * SAFETY_STOCK_FACTOR if avg_daily_sales else 10)
        stock_rows.append({
            "product_id": pid,
            "current_stock": current_stock,
            "reorder_point": reorder_point,
            "lead_time_days": 7,
            "last_updated": (start_date + timedelta(days=days - 1)).strftime("%Y-%m-%d"),
        })

    stock_df = pd.DataFrame(stock_rows)

    sales_df.to_csv(output_dir / "sales.csv", index=False)
    purchases_df.to_csv(output_dir / "purchases.csv", index=False)
    stock_df.to_csv(output_dir / "stock.csv", index=False)

    print(f"Generated data for {len(PRODUCTS)} products over {days} days")
    print(f"  Sales records: {len(sales_df)}")
    print(f"  Purchase records: {len(purchases_df)}")
    print(f"  Output directory: {output_dir}")


def main():
    parser = argparse.ArgumentParser(description="Generate sample pharmacy data")
    parser.add_argument("--output", type=str, default="data", help="Output directory")
    parser.add_argument("--days", type=int, default=365, help="Number of days of history")
    args = parser.parse_args()
    generate_data(Path(args.output), args.days)


if __name__ == "__main__":
    main()

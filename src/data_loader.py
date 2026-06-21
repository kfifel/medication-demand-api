"""Data loading and feature engineering for demand forecasting."""

from datetime import datetime, timedelta

import pandas as pd

from src.config import PRODUCTS_FILE, PURCHASES_FILE, SALES_FILE, STOCK_FILE


def load_products() -> pd.DataFrame:
    return pd.read_csv(PRODUCTS_FILE)


def load_sales() -> pd.DataFrame:
    df = pd.read_csv(SALES_FILE)
    df["date"] = pd.to_datetime(df["date"])
    return df


def load_purchases() -> pd.DataFrame:
    df = pd.read_csv(PURCHASES_FILE)
    df["date"] = pd.to_datetime(df["date"])
    return df


def load_stock() -> pd.DataFrame:
    return pd.read_csv(STOCK_FILE)


def build_daily_demand(sales: pd.DataFrame) -> pd.DataFrame:
    """Aggregate sales to daily demand per product."""
    daily = (
        sales.groupby(["product_id", "date"])["quantity"]
        .sum()
        .reset_index()
        .rename(columns={"quantity": "demand"})
    )
    return daily


def build_training_features(daily_demand: pd.DataFrame) -> pd.DataFrame:
    """Create lag and rolling features for supervised learning."""
    rows = []
    for product_id, group in daily_demand.groupby("product_id"):
        group = group.sort_values("date").copy()
        group["day_of_week"] = group["date"].dt.dayofweek
        group["month"] = group["date"].dt.month
        group["day_of_year"] = group["date"].dt.dayofyear

        for lag in [1, 7, 14, 30]:
            group[f"lag_{lag}"] = group["demand"].shift(lag)

        group["rolling_7"] = group["demand"].rolling(7, min_periods=1).mean()
        group["rolling_30"] = group["demand"].rolling(30, min_periods=1).mean()
        group["rolling_std_7"] = group["demand"].rolling(7, min_periods=1).std().fillna(0)

        rows.append(group)

    features = pd.concat(rows, ignore_index=True)
    features = features.dropna(subset=["lag_30"])
    return features


def get_product_history(product_id: str, sales: pd.DataFrame, days: int = 60) -> pd.DataFrame:
    """Get recent daily demand for a single product."""
    daily = build_daily_demand(sales)
    product_data = daily[daily["product_id"] == product_id].sort_values("date")
    if product_data.empty:
        return pd.DataFrame(columns=["date", "product_id", "demand"])
    cutoff = product_data["date"].max() - timedelta(days=days)
    return product_data[product_data["date"] >= cutoff]


def get_data_summary() -> dict:
    """Return summary statistics for API / documentation."""
    sales = load_sales()
    products = load_products()
    stock = load_stock()
    daily = build_daily_demand(sales)

    return {
        "total_products": len(products),
        "total_sales_records": len(sales),
        "date_range": {
            "start": sales["date"].min().strftime("%Y-%m-%d"),
            "end": sales["date"].max().strftime("%Y-%m-%d"),
        },
        "total_units_sold": int(sales["quantity"].sum()),
        "products_with_low_stock": int(
            stock[stock["current_stock"] <= stock["reorder_point"]].shape[0]
        ),
        "avg_daily_demand_per_product": round(
            daily.groupby("product_id")["demand"].mean().mean(), 2
        ),
    }

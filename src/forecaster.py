"""Demand forecasting model using gradient boosting on lag features."""

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from src.config import FORECASTER_MODEL_FILE, FORECAST_HORIZON_DAYS
from src.data_loader import build_daily_demand, build_training_features, load_sales

FEATURE_COLUMNS = [
    "day_of_week", "month", "day_of_year",
    "lag_1", "lag_7", "lag_14", "lag_30",
    "rolling_7", "rolling_30", "rolling_std_7",
]


class DemandForecaster:
    """Predicts future medication demand per product."""

    def __init__(self):
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=4,
            learning_rate=0.1,
            random_state=42,
        )
        self.is_trained = False

    def train(self, sales: pd.DataFrame | None = None) -> dict:
        if sales is None:
            sales = load_sales()

        daily = build_daily_demand(sales)
        features = build_training_features(daily)

        X = features[FEATURE_COLUMNS]
        y = features["demand"]

        self.model.fit(X, y)
        self.is_trained = True

        predictions = self.model.predict(X)
        metrics = {
            "mae": round(mean_absolute_error(y, predictions), 2),
            "rmse": round(np.sqrt(mean_squared_error(y, predictions)), 2),
            "training_samples": len(X),
            "products": features["product_id"].nunique(),
        }
        return metrics

    def save(self, path=None) -> None:
        path = path or FORECASTER_MODEL_FILE
        joblib.dump(self, path)

    @classmethod
    def load(cls, path=None) -> "DemandForecaster":
        path = path or FORECASTER_MODEL_FILE
        return joblib.load(path)

    def _build_prediction_row(
        self, history: pd.DataFrame, target_date: pd.Timestamp
    ) -> dict:
        history = history.sort_values("date")
        demands = history["demand"].tolist()
        dates = history["date"].tolist()

        while len(demands) < 30:
            demands.insert(0, demands[0] if demands else 0)
            dates.insert(0, target_date - pd.Timedelta(days=len(demands)))

        row = {
            "day_of_week": target_date.dayofweek,
            "month": target_date.month,
            "day_of_year": target_date.dayofyear,
            "lag_1": demands[-1],
            "lag_7": demands[-7] if len(demands) >= 7 else demands[-1],
            "lag_14": demands[-14] if len(demands) >= 14 else demands[-1],
            "lag_30": demands[-30] if len(demands) >= 30 else demands[-1],
            "rolling_7": np.mean(demands[-7:]),
            "rolling_30": np.mean(demands[-30:]),
            "rolling_std_7": np.std(demands[-7:]),
        }
        return row

    def predict_product(
        self,
        product_id: str,
        sales: pd.DataFrame,
        horizon_days: int = FORECAST_HORIZON_DAYS,
    ) -> list[dict]:
        if not self.is_trained:
            raise RuntimeError("Model is not trained. Run train() first.")

        daily = build_daily_demand(sales)
        product_daily = daily[daily["product_id"] == product_id].sort_values("date")

        if product_daily.empty:
            return []

        last_date = product_daily["date"].max()
        history = product_daily.copy()
        predictions = []

        for day in range(1, horizon_days + 1):
            target_date = last_date + pd.Timedelta(days=day)
            row = self._build_prediction_row(history, target_date)
            X = pd.DataFrame([row])[FEATURE_COLUMNS]
            pred_demand = max(0, round(self.model.predict(X)[0], 1))

            predictions.append({
                "date": target_date.strftime("%Y-%m-%d"),
                "predicted_demand": pred_demand,
            })

            history = pd.concat([
                history,
                pd.DataFrame({
                    "date": [target_date],
                    "product_id": [product_id],
                    "demand": [pred_demand],
                }),
            ], ignore_index=True)

        return predictions

    def predict_all(
        self,
        sales: pd.DataFrame,
        horizon_days: int = FORECAST_HORIZON_DAYS,
    ) -> dict[str, list[dict]]:
        daily = build_daily_demand(sales)
        product_ids = daily["product_id"].unique()
        return {
            pid: self.predict_product(pid, sales, horizon_days)
            for pid in product_ids
        }

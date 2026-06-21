"""Restocking recommendation engine based on forecasts and stock levels."""

from dataclasses import dataclass
from enum import Enum

import pandas as pd

from src.config import DEFAULT_LEAD_TIME_DAYS, FORECAST_HORIZON_DAYS, SAFETY_STOCK_FACTOR


class Priority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


@dataclass
class RestockRecommendation:
    product_id: str
    product_name: str
    category: str
    current_stock: int
    reorder_point: int
    predicted_demand_30d: float
    recommended_order_quantity: int
    days_until_stockout: float
    priority: Priority
    reason: str

    def to_dict(self) -> dict:
        return {
            "product_id": self.product_id,
            "product_name": self.product_name,
            "category": self.category,
            "current_stock": self.current_stock,
            "reorder_point": self.reorder_point,
            "predicted_demand_30d": round(self.predicted_demand_30d, 1),
            "recommended_order_quantity": self.recommended_order_quantity,
            "days_until_stockout": round(self.days_until_stockout, 1),
            "priority": self.priority.value,
            "reason": self.reason,
        }


class RestockRecommender:
    """Generates prioritized restocking recommendations."""

    def __init__(
        self,
        safety_factor: float = SAFETY_STOCK_FACTOR,
        lead_time_days: int = DEFAULT_LEAD_TIME_DAYS,
    ):
        self.safety_factor = safety_factor
        self.lead_time_days = lead_time_days

    def _compute_priority(
        self, days_until_stockout: float, current_stock: int, reorder_point: int
    ) -> Priority:
        if current_stock <= 0 or days_until_stockout <= self.lead_time_days:
            return Priority.CRITICAL
        if days_until_stockout <= self.lead_time_days * 2:
            return Priority.HIGH
        if current_stock <= reorder_point:
            return Priority.MEDIUM
        if days_until_stockout <= 30:
            return Priority.LOW
        return Priority.NONE

    def recommend(
        self,
        products: pd.DataFrame,
        stock: pd.DataFrame,
        forecasts: dict[str, list[dict]],
    ) -> list[RestockRecommendation]:
        recommendations = []

        for _, product in products.iterrows():
            pid = product["product_id"]
            stock_row = stock[stock["product_id"] == pid]

            if stock_row.empty:
                continue

            current_stock = int(stock_row.iloc[0]["current_stock"])
            reorder_point = int(stock_row.iloc[0]["reorder_point"])
            lead_time = int(stock_row.iloc[0].get("lead_time_days", self.lead_time_days))

            product_forecast = forecasts.get(pid, [])
            if not product_forecast:
                continue

            total_predicted = sum(f["predicted_demand"] for f in product_forecast)
            avg_daily_demand = total_predicted / len(product_forecast)

            days_until_stockout = (
                current_stock / avg_daily_demand if avg_daily_demand > 0 else 999
            )

            priority = self._compute_priority(
                days_until_stockout, current_stock, reorder_point
            )

            if priority == Priority.NONE:
                continue

            safety_stock = int(avg_daily_demand * lead_time * self.safety_factor)
            demand_during_lead = int(avg_daily_demand * lead_time)
            recommended_qty = max(
                0,
                int(total_predicted + safety_stock - current_stock),
            )

            if priority == Priority.CRITICAL:
                reason = (
                    f"Stock critically low ({current_stock} units). "
                    f"Estimated stockout in {days_until_stockout:.0f} days."
                )
            elif current_stock <= reorder_point:
                reason = (
                    f"Current stock ({current_stock}) below reorder point ({reorder_point})."
                )
            else:
                reason = (
                    f"Predicted demand of {total_predicted:.0f} units "
                    f"over next {len(product_forecast)} days exceeds available stock."
                )

            recommendations.append(
                RestockRecommendation(
                    product_id=pid,
                    product_name=product["name"],
                    category=product["category"],
                    current_stock=current_stock,
                    reorder_point=reorder_point,
                    predicted_demand_30d=total_predicted,
                    recommended_order_quantity=recommended_qty,
                    days_until_stockout=days_until_stockout,
                    priority=priority,
                    reason=reason,
                )
            )

        priority_order = {
            Priority.CRITICAL: 0,
            Priority.HIGH: 1,
            Priority.MEDIUM: 2,
            Priority.LOW: 3,
        }
        recommendations.sort(
            key=lambda r: (priority_order[r.priority], -r.predicted_demand_30d)
        )
        return recommendations

    def get_inventory_health(
        self,
        products: pd.DataFrame,
        stock: pd.DataFrame,
        forecasts: dict[str, list[dict]],
    ) -> dict:
        all_recs = self.recommend(
            products, stock, forecasts
        )
        critical = sum(1 for r in all_recs if r.priority == Priority.CRITICAL)
        high = sum(1 for r in all_recs if r.priority == Priority.HIGH)
        medium = sum(1 for r in all_recs if r.priority == Priority.MEDIUM)
        low = sum(1 for r in all_recs if r.priority == Priority.LOW)
        healthy = len(products) - len(all_recs)

        total_stock_value = 0
        for _, product in products.iterrows():
            stock_row = stock[stock["product_id"] == product["product_id"]]
            if not stock_row.empty:
                total_stock_value += (
                    stock_row.iloc[0]["current_stock"] * product["unit_price"]
                )

        return {
            "total_products": len(products),
            "healthy_products": healthy,
            "needs_restocking": len(all_recs),
            "priority_breakdown": {
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low,
            },
            "total_inventory_value": round(total_stock_value, 2),
        }

"""Pydantic schemas for API request/response models."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    version: str = "1.0.0"


class ProductResponse(BaseModel):
    product_id: str
    name: str
    category: str
    unit_price: float
    current_stock: int | None = None
    reorder_point: int | None = None


class DemandPrediction(BaseModel):
    date: str
    predicted_demand: float


class ForecastResponse(BaseModel):
    product_id: str
    product_name: str
    horizon_days: int
    total_predicted_demand: float
    predictions: list[DemandPrediction]


class RestockRecommendationResponse(BaseModel):
    product_id: str
    product_name: str
    category: str
    current_stock: int
    reorder_point: int
    predicted_demand_30d: float
    recommended_order_quantity: int
    days_until_stockout: float
    priority: str
    reason: str


class RecommendationsResponse(BaseModel):
    total_recommendations: int
    recommendations: list[RestockRecommendationResponse]


class InventoryHealthResponse(BaseModel):
    total_products: int
    healthy_products: int
    needs_restocking: int
    priority_breakdown: dict[str, int]
    total_inventory_value: float


class DataSummaryResponse(BaseModel):
    total_products: int
    total_sales_records: int
    date_range: dict[str, str]
    total_units_sold: int
    products_with_low_stock: int
    avg_daily_demand_per_product: float


class TrainResponse(BaseModel):
    status: str
    metrics: dict

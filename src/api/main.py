"""FastAPI application for medication demand prediction and restocking."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from src.api.schemas import (
    DataSummaryResponse,
    ForecastResponse,
    HealthResponse,
    InventoryHealthResponse,
    ProductResponse,
    RecommendationsResponse,
    RestockRecommendationResponse,
    TrainResponse,
)
from src.config import FORECASTER_MODEL_FILE, FORECAST_HORIZON_DAYS
from src.data_loader import (
    get_data_summary,
    load_products,
    load_sales,
    load_stock,
)
from src.forecaster import DemandForecaster
from src.recommender import RestockRecommender

forecaster: DemandForecaster | None = None
recommender = RestockRecommender()


def _load_forecaster() -> DemandForecaster | None:
    if FORECASTER_MODEL_FILE.exists():
        return DemandForecaster.load()
    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global forecaster
    forecaster = _load_forecaster()
    yield


app = FastAPI(
    title="Medication Demand Prediction API",
    description=(
        "Predictive service for pharmacy inventory management. "
        "Forecasts medication demand and generates restocking recommendations "
        "based on historical sales, purchases, and stock levels."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return HealthResponse(
        status="healthy",
        model_loaded=forecaster is not None and forecaster.is_trained,
    )


@app.get("/data/summary", response_model=DataSummaryResponse, tags=["Data"])
def data_summary():
    try:
        summary = get_data_summary()
        return DataSummaryResponse(**summary)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=f"Data not found: {e}")


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def list_products():
    products = load_products()
    stock = load_stock()
    stock_map = stock.set_index("product_id")

    result = []
    for _, row in products.iterrows():
        pid = row["product_id"]
        stock_info = stock_map.loc[pid] if pid in stock_map.index else None
        result.append(
            ProductResponse(
                product_id=pid,
                name=row["name"],
                category=row["category"],
                unit_price=row["unit_price"],
                current_stock=int(stock_info["current_stock"]) if stock_info is not None else None,
                reorder_point=int(stock_info["reorder_point"]) if stock_info is not None else None,
            )
        )
    return result


@app.get("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
def get_product(product_id: str):
    products = load_products()
    product = products[products["product_id"] == product_id]
    if product.empty:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    row = product.iloc[0]
    stock = load_stock()
    stock_row = stock[stock["product_id"] == product_id]

    return ProductResponse(
        product_id=row["product_id"],
        name=row["name"],
        category=row["category"],
        unit_price=row["unit_price"],
        current_stock=int(stock_row.iloc[0]["current_stock"]) if not stock_row.empty else None,
        reorder_point=int(stock_row.iloc[0]["reorder_point"]) if not stock_row.empty else None,
    )


@app.post("/model/train", response_model=TrainResponse, tags=["Model"])
def train_model():
    global forecaster
    sales = load_sales()
    forecaster = DemandForecaster()
    metrics = forecaster.train(sales)
    forecaster.save()
    return TrainResponse(status="success", metrics=metrics)


@app.get("/predict/{product_id}", response_model=ForecastResponse, tags=["Prediction"])
def predict_demand(
    product_id: str,
    horizon_days: int = Query(default=FORECAST_HORIZON_DAYS, ge=1, le=90),
):
    if forecaster is None or not forecaster.is_trained:
        raise HTTPException(
            status_code=503,
            detail="Model not trained. Call POST /model/train first.",
        )

    products = load_products()
    product = products[products["product_id"] == product_id]
    if product.empty:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    sales = load_sales()
    predictions = forecaster.predict_product(product_id, sales, horizon_days)
    if not predictions:
        raise HTTPException(
            status_code=404,
            detail=f"No sales history for product {product_id}",
        )

    total = sum(p["predicted_demand"] for p in predictions)
    return ForecastResponse(
        product_id=product_id,
        product_name=product.iloc[0]["name"],
        horizon_days=horizon_days,
        total_predicted_demand=round(total, 1),
        predictions=predictions,
    )


@app.get("/predicts/all", tags=["Prediction"])
def predict_all_demand(
    horizon_days: int = Query(default=FORECAST_HORIZON_DAYS, ge=1, le=90),
):
    if forecaster is None or not forecaster.is_trained:
        raise HTTPException(
            status_code=503,
            detail="Model not trained. Call POST /model/train first.",
        )

    sales = load_sales()
    products = load_products()
    all_forecasts = forecaster.predict_all(sales, horizon_days)

    results = []
    for pid, predictions in all_forecasts.items():
        product = products[products["product_id"] == pid]
        name = product.iloc[0]["name"] if not product.empty else pid
        total = sum(p["predicted_demand"] for p in predictions)
        results.append({
            "product_id": pid,
            "product_name": name,
            "total_predicted_demand": round(total, 1),
            "predictions": predictions,
        })

    return {"horizon_days": horizon_days, "forecasts": results}


@app.get("/recommendations", response_model=RecommendationsResponse, tags=["Recommendations"])
def get_recommendations(
    priority: str | None = Query(
        default=None,
        description="Filter by priority: critical, high, medium, low",
    ),
    horizon_days: int = Query(default=FORECAST_HORIZON_DAYS, ge=1, le=90),
):
    if forecaster is None or not forecaster.is_trained:
        raise HTTPException(
            status_code=503,
            detail="Model not trained. Call POST /model/train first.",
        )

    products = load_products()
    stock = load_stock()
    sales = load_sales()
    forecasts = forecaster.predict_all(sales, horizon_days)

    recommendations = recommender.recommend(products, stock, forecasts)

    if priority:
        priority = priority.lower()
        recommendations = [r for r in recommendations if r.priority.value == priority]

    rec_responses = [
        RestockRecommendationResponse(**r.to_dict()) for r in recommendations
    ]
    return RecommendationsResponse(
        total_recommendations=len(rec_responses),
        recommendations=rec_responses,
    )


@app.get("/inventory/health", response_model=InventoryHealthResponse, tags=["Inventory"])
def inventory_health(
    horizon_days: int = Query(default=FORECAST_HORIZON_DAYS, ge=1, le=90),
):
    if forecaster is None or not forecaster.is_trained:
        raise HTTPException(
            status_code=503,
            detail="Model not trained. Call POST /model/train first.",
        )

    products = load_products()
    stock = load_stock()
    sales = load_sales()
    forecasts = forecaster.predict_all(sales, horizon_days)

    health = recommender.get_inventory_health(products, stock, forecasts)
    return InventoryHealthResponse(**health)

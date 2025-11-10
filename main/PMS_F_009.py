"""
pms-f-006-replenishment.py

User Story:
As a store manager, I want the system to generate replenishment suggestions
based on demand forecasting so that I can maintain optimal stock levels.
"""

import mysql.connector
from dataclasses import dataclass
import datetime
import math
import statistics
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("replenishment")

# --------------------------- CONFIGURATION --------------------------- #
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "my3qlPassword",
    "database": "inventory"
}

# Safety stock defaults (can be tuned per category)
DEFAULT_SAFETY_STOCK = 100
DEFAULT_LEAD_TIME_DAYS = 5
DEFAULT_MIN_ORDER_QTY = 50

# --------------------------- DATA CLASSES --------------------------- #
@dataclass
class Product:
    prod_id: str
    name: str
    manufacturer: str
    price: float
    quantity: int
    stock: int
    expiry_date: datetime.date
    stocking_date: datetime.date
    transaction_date: datetime.date


@dataclass
class ReplenishmentSuggestion:
    prod_id: str
    name: str
    current_stock: int
    forecasted_daily_demand: float
    projected_stock_at_lead_time: float
    safety_stock: int
    suggested_order_qty: int
    reason: str
    generated_at: datetime.datetime


# --------------------------- CORE LOGIC --------------------------- #
def forecast_daily_demand(quantities: list[int]) -> float:
    """Simple moving average forecast"""
    if not quantities:
        return 0.0
    window = quantities[-7:] if len(quantities) > 7 else quantities
    return statistics.mean(window)


def generate_suggestion(product: Product, daily_demand: float) -> ReplenishmentSuggestion | None:
    """Generate replenishment suggestion for one product"""
    lead_time_days = DEFAULT_LEAD_TIME_DAYS
    safety_stock = DEFAULT_SAFETY_STOCK
    coverage_demand = daily_demand * lead_time_days
    projected_stock = product.stock - coverage_demand

    if projected_stock < safety_stock:
        deficit = safety_stock - projected_stock
        suggested_qty = math.ceil(max(deficit, DEFAULT_MIN_ORDER_QTY))
        reason = (f"Projected stock ({projected_stock:.1f}) falls below safety stock ({safety_stock}). "
                  f"Forecasted daily demand: {daily_demand:.1f}")
        return ReplenishmentSuggestion(
            prod_id=product.prod_id,
            name=product.name,
            current_stock=product.stock,
            forecasted_daily_demand=round(daily_demand, 2),
            projected_stock_at_lead_time=round(projected_stock, 2),
            safety_stock=safety_stock,
            suggested_order_qty=suggested_qty,
            reason=reason,
            generated_at=datetime.datetime.utcnow()
        )
    return None


# --------------------------- DATABASE ACCESS --------------------------- #
def fetch_products() -> list[Product]:
    """Fetch products table data"""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    products = []
    for row in rows:
        products.append(Product(
            prod_id=row["Prod ID"],
            name=row["Prod Name"],
            manufacturer=row["Manufacturer Name"],
            price=float(row["Price"]),
            quantity=int(row["Quantity"]),
            stock=int(row["Stock"]),
            expiry_date=row["Expiry Date"],
            stocking_date=row["Stocking Date"],
            transaction_date=row["Transaction Date"],
        ))
    return products


# --------------------------- MAIN SERVICE --------------------------- #
def run_replenishment_cycle():
    products = fetch_products()
    suggestions = []

    logger.info(f"Processing {len(products)} products...")

    for product in products:
        # simulate recent demand history from Quantity
        demand_history = [max(1, product.quantity // 10) for _ in range(14)]  # mock recent 2 weeks
        daily_demand = forecast_daily_demand(demand_history)
        suggestion = generate_suggestion(product, daily_demand)
        if suggestion:
            suggestions.append(suggestion)
            logger.info(f"Generated suggestion for {product.name} → {suggestion.suggested_order_qty} units")

    if not suggestions:
        print("\n✅ No replenishment needed. Stocks are sufficient.")
    else:
        print("\n🧾 Replenishment Suggestions:")
        print("-" * 80)
        for s in suggestions:
            print(f"{s.prod_id} | {s.name}")
            print(f"Current Stock: {s.current_stock}")
            print(f"Forecasted Demand: {s.forecasted_daily_demand}/day")
            print(f"Projected Stock: {s.projected_stock_at_lead_time}")
            print(f"Safety Stock: {s.safety_stock}")
            print(f"Suggested Order Qty: {s.suggested_order_qty}")
            print(f"Reason: {s.reason}")
            print(f"Generated: {s.generated_at}\n")

    return suggestions


# --------------------------- RUN --------------------------- #
if __name__ == "__main__":
    run_replenishment_cycle()

from app.tools.inventory_tool import get_inventory_status
from app.tools.forecast_tool import forecast_demand


def calculate_reorder_recommendation(
    city: str = None,
    product_name: str = None,
    category: str = None,
    brand: str = None,
    forecast_days: int = 3
):
    """
    This tool combines inventory + forecast to generate milk replenishment recommendations.

    Business logic:
    - Milk has short shelf life, so we use a 3-day demand forecast.
    - If current stock is below reorder point, it is already low stock.
    - If forecasted 3-day demand is greater than current stock, it has stock-out risk.
    - Safety stock is estimated as 1 day of average sales.
    - Recommended reorder = forecasted demand + safety stock - current stock.
    """

    inventory_data = get_inventory_status(
        city=city,
        product_name=product_name,
        category=category,
        brand=brand
    )

    forecast_data = forecast_demand(
        city=city,
        product_name=product_name,
        category=category,
        brand=brand,
        forecast_days=forecast_days
    )

    recommendations = []

    for inventory_item in inventory_data:
        matching_forecast = next(
            (
                forecast_item
                for forecast_item in forecast_data
                if forecast_item["store_id"] == inventory_item["store_id"]
                and forecast_item["product_id"] == inventory_item["product_id"]
            ),
            None
        )

        if not matching_forecast:
            continue

        current_stock = inventory_item["current_stock"]
        reorder_point = inventory_item["reorder_point"]
        forecasted_demand = matching_forecast["forecasted_demand"]
        avg_daily_sales = matching_forecast["avg_daily_sales"]

        safety_stock = round(avg_daily_sales)

        stock_coverage_days = round(current_stock / avg_daily_sales, 2) if avg_daily_sales > 0 else 999

        shortage_quantity = max(forecasted_demand - current_stock, 0)

        recommended_reorder_quantity = max(
            forecasted_demand + safety_stock - current_stock,
            0
        )

        # if current_stock < reorder_point and forecasted_demand > current_stock:
        #     risk_level = "HIGH"
        # elif forecasted_demand > current_stock:
        #     risk_level = "MEDIUM"
        # elif current_stock < reorder_point:
        #     risk_level = "LOW"
        # else:
        #     risk_level = "NO_RISK"

        if current_stock < reorder_point and forecasted_demand > current_stock:
            risk_level = "HIGH"
        elif forecasted_demand > current_stock:
            risk_level = "MEDIUM"
        else:
            risk_level = "NO_RISK"

        recommendations.append({
            "store_id": inventory_item["store_id"],
            "store_name": inventory_item["store_name"],
            "city": inventory_item["city"],
            "state": inventory_item["state"],
            "region": inventory_item["region"],
            "product_id": inventory_item["product_id"],
            "product_name": inventory_item["product_name"],
            "brand": inventory_item["brand"],
            "category": inventory_item["category"],
            "sub_category": inventory_item["sub_category"],
            "pack_size": inventory_item["pack_size"],
            "shelf_life_days": inventory_item["shelf_life_days"],
            "current_stock": current_stock,
            "reorder_point": reorder_point,
            "avg_daily_sales": avg_daily_sales,
            "forecast_days": forecast_days,
            "forecasted_demand": forecasted_demand,
            "stock_coverage_days": stock_coverage_days,
            "safety_stock": safety_stock,
            "shortage_quantity": shortage_quantity,
            "recommended_reorder_quantity": recommended_reorder_quantity,
            "stock_status": inventory_item["stock_status"],
            "movement_type": matching_forecast["movement_type"],
            "risk_level": risk_level
        })

    return recommendations
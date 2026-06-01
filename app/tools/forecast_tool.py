from app.tools.sales_tool import get_sales_velocity


def forecast_demand(
    city: str = None,
    product_name: str = None,
    category: str = None,
    brand: str = None,
    forecast_days: int = 3
):
    """
    This tool forecasts short-term demand for fresh milk SKUs.

    MVP forecasting logic:
    forecasted_demand = avg_daily_sales * forecast_days

    Since milk has short shelf life, we use a 3-day forecast horizon.
    """

    sales_velocity = get_sales_velocity(
        city=city,
        product_name=product_name,
        category=category,
        brand=brand
    )

    forecast_results = []

    for item in sales_velocity:
        avg_daily_sales = item["avg_daily_sales"]
        forecasted_demand = round(avg_daily_sales * forecast_days)

        forecast_results.append({
            "store_id": item["store_id"],
            "store_name": item["store_name"],
            "city": item["city"],
            "state": item["state"],
            "region": item["region"],
            "product_id": item["product_id"],
            "product_name": item["product_name"],
            "brand": item["brand"],
            "category": item["category"],
            "sub_category": item["sub_category"],
            "pack_size": item["pack_size"],
            "shelf_life_days": item["shelf_life_days"],
            "avg_daily_sales": avg_daily_sales,
            "forecast_days": forecast_days,
            "forecasted_demand": forecasted_demand,
            "movement_type": item["movement_type"]
        })

    return forecast_results
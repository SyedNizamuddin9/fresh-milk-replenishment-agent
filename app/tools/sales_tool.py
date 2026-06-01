import pandas as pd


CATEGORY_FAST_MOVING_THRESHOLDS = {
    "Dairy": 25
}


def classify_movement(row):
    """
    Classifies SKU movement using category-wise threshold.
    For this project, we focus on fresh milk under Dairy.
    """

    category = row["category"]
    avg_daily_sales = row["avg_daily_sales"]

    threshold = CATEGORY_FAST_MOVING_THRESHOLDS.get(category, 25)

    if avg_daily_sales >= threshold:
        return "FAST_MOVING"

    return "NORMAL_MOVING"


def get_sales_velocity(
    city: str = None,
    product_name: str = None,
    category: str = None,
    brand: str = None
):
    """
    This tool calculates recent sales velocity for milk SKUs.

    Sales velocity means:
    - total units sold
    - average daily sales
    - promo days
    - movement classification
    """

    stores_df = pd.read_csv("data/stores.csv")
    products_df = pd.read_csv("data/products.csv")
    sales_df = pd.read_csv("data/sales.csv")

    sales_with_stores = sales_df.merge(
        stores_df,
        on="store_id",
        how="left"
    )

    full_sales = sales_with_stores.merge(
        products_df,
        on="product_id",
        how="left"
    )

    if city:
        full_sales = full_sales[
            full_sales["city"].str.lower() == city.lower()
        ]

    if product_name:
        full_sales = full_sales[
            full_sales["product_name"].str.lower().str.contains(product_name.lower())
        ]

    if category:
        full_sales = full_sales[
            full_sales["category"].str.lower() == category.lower()
        ]

    if brand:
        full_sales = full_sales[
            full_sales["brand"].str.lower() == brand.lower()
        ]

    if full_sales.empty:
        return []

    grouped_sales = (
        full_sales
        .groupby(
            [
                "store_id",
                "store_name",
                "city",
                "state",
                "region",
                "product_id",
                "product_name",
                "brand",
                "category",
                "sub_category",
                "pack_size",
                "shelf_life_days"
            ],
            as_index=False
        )
        .agg(
            total_units_sold=("units_sold", "sum"),
            sales_days=("date", "nunique"),
            promo_days=("promo_flag", "sum")
        )
    )

    grouped_sales["avg_daily_sales"] = (
        grouped_sales["total_units_sold"] / grouped_sales["sales_days"]
    ).round(2)

    grouped_sales["movement_type"] = grouped_sales.apply(
        classify_movement,
        axis=1
    )

    return grouped_sales.to_dict(orient="records")
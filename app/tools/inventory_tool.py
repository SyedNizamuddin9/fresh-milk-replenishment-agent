import pandas as pd


def get_inventory_status(city: str = None, product_name: str = None, category: str = None, brand: str = None):
    """
    This tool checks current inventory status store-wise.

    It reads:
    - stores.csv
    - products.csv
    - inventory.csv

    Then joins them together and filters based on city/product/category/brand.
    """

    stores_df = pd.read_csv("data/stores.csv")
    products_df = pd.read_csv("data/products.csv")
    inventory_df = pd.read_csv("data/inventory.csv")

    inventory_with_stores = inventory_df.merge(
        stores_df,
        on="store_id",
        how="left"
    )

    full_inventory = inventory_with_stores.merge(
        products_df,
        on="product_id",
        how="left"
    )

    if city:
        full_inventory = full_inventory[
            full_inventory["city"].str.lower() == city.lower()
        ]

    if product_name:
        full_inventory = full_inventory[
            full_inventory["product_name"].str.lower().str.contains(product_name.lower())
        ]

    if category:
        full_inventory = full_inventory[
            full_inventory["category"].str.lower() == category.lower()
        ]

    if brand:
        full_inventory = full_inventory[
            full_inventory["brand"].str.lower() == brand.lower()
        ]

    full_inventory["stock_status"] = full_inventory.apply(
        lambda row: "LOW_STOCK" if row["current_stock"] < row["reorder_point"] else "OK",
        axis=1
    )

    result = full_inventory[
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
            "shelf_life_days",
            "current_stock",
            "reorder_point",
            "max_capacity",
            "stock_status"
        ]
    ]

    return result.to_dict(orient="records")
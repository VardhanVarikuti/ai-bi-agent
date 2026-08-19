import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sqlalchemy import text

load_dotenv()

# Get project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data_path = os.path.join(BASE_DIR, "data", "olist")

print("Using data path:", data_path)
# -----------------------------
# 1. DATABASE CONNECTION
# -----------------------------

engine = create_engine(os.getenv("DATABASE_URL"))

# -----------------------------
# 2. LOAD CSV FILES
# -----------------------------


orders = pd.read_csv(os.path.join(data_path, "olist_orders_dataset.csv"))
order_items = pd.read_csv(os.path.join(data_path, "olist_order_items_dataset.csv"))
customers = pd.read_csv(os.path.join(data_path, "olist_customers_dataset.csv"))
products = pd.read_csv(os.path.join(data_path, "olist_products_dataset.csv"))
payments = pd.read_csv(os.path.join(data_path, "olist_order_payments_dataset.csv"))

# -----------------------------
# 3. CLEAN + TRANSFORM
# -----------------------------

# Convert dates
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

# -----------------------------
# CUSTOMERS TABLE
# -----------------------------
customers_clean = customers[[
    "customer_id",
    "customer_city",
    "customer_state"
]].copy()

customers_clean.columns = [
    "customer_id",
    "city",
    "segment"
]

# -----------------------------
# PRODUCTS TABLE
# -----------------------------
products_clean = products[[
    "product_id",
    "product_category_name"
]].copy()

products_clean.columns = [
    "product_id",
    "category"
]

products_clean["cost_price"] = 0  # placeholder

# -----------------------------
# ORDERS FACT TABLE
# -----------------------------

# Merge orders + order_items
orders_full = orders.merge(
    order_items,
    on="order_id",
    how="inner"
)

# Merge payments
payments_grouped = payments.groupby("order_id")["payment_value"].sum().reset_index()

orders_full = orders_full.merge(
    payments_grouped,
    on="order_id",
    how="left"
)

# Merge customers for region
orders_full = orders_full.merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left"
)

orders_clean = orders_full[[
    "order_id",
    "customer_id",
    "product_id",
    "order_purchase_timestamp",
    "order_item_id",
    "payment_value",
    "customer_state"
]].copy()

orders_clean.columns = [
    "order_id",
    "customer_id",
    "product_id",
    "order_date",
    "quantity",
    "price",
    "region"
]

# -----------------------------
# 4. INSERT INTO POSTGRESQL
# -----------------------------
with engine.connect() as conn:
    conn.execute(text("DROP TABLE IF EXISTS orders CASCADE;"))
    conn.execute(text("DROP TABLE IF EXISTS products CASCADE;"))
    conn.execute(text("DROP TABLE IF EXISTS customers CASCADE;"))
    
 
    conn.commit() 
    print("🗑️ Old tables cleared.")


customers_clean.to_sql("customers", engine, if_exists="replace", index=False)
products_clean.to_sql("products", engine, if_exists="replace", index=False)
orders_clean.to_sql("orders", engine, if_exists="replace", index=False)
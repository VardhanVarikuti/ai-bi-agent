import pandas as pd
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

# 1. Load the .env file
load_dotenv()

# 2. Get the value of the variable from the environment
database_url = os.getenv("DATABASE_URL")

# 3. Check if it exists to avoid passing 'None'
if not database_url:
    raise ValueError("DATABASE_URL not found. Did you create a .env file?")

# 4. Pass the variable (no quotes!), not the string "DATABASE_URL"
engine = create_engine(database_url)

def run_query(sql: str):
    return pd.read_sql(sql, engine)

def get_schema():
    return """
customers(customer_id, city, segment)
products(product_id, category, cost_price)
orders(order_id, customer_id, product_id, order_date, quantity, price, region)
"""
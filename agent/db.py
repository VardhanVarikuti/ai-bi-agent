import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import SQLAlchemyError


# ==========================================================
# Environment / Database Setup
# ==========================================================

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise ValueError(
        "DATABASE_URL not found. "
        "Did you create a .env file?"
    )

engine = create_engine(
    database_url,
    pool_pre_ping=True
)


# ==========================================================
# Execute SQL
# ==========================================================

def run_query(sql: str):
    """
    Execute a SQL query and return the result as a DataFrame.

    PostgreSQL is the source of truth for analytical data.
    """

    if not sql or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    try:
        return pd.read_sql(sql, engine)

    except SQLAlchemyError as e:
        raise RuntimeError(
            f"Database query failed: {str(e)}"
        ) from e


# ==========================================================
# Complete Database Schema
# ==========================================================

def get_schema():
    """
    Dynamically read the complete database schema
    directly from PostgreSQL.

    PostgreSQL remains the source of truth.

    Returns:
        dict:
            {
                "table_name": {
                    "columns": [...],
                    "foreign_keys": [...]
                }
            }
    """

    inspector = inspect(engine)

    schema = {}

    for table_name in inspector.get_table_names():

        # --------------------------------------------------
        # Columns
        # --------------------------------------------------

        columns = []

        for column in inspector.get_columns(table_name):

            columns.append({
                "name": column["name"],
                "type": str(column["type"]),
                "nullable": column["nullable"]
            })

        # --------------------------------------------------
        # Foreign Keys
        # --------------------------------------------------

        foreign_keys = []

        for fk in inspector.get_foreign_keys(table_name):

            foreign_keys.append({
                "column": fk["constrained_columns"],
                "references_table": fk["referred_table"],
                "references_column": fk["referred_columns"]
            })

        schema[table_name] = {
            "columns": columns,
            "foreign_keys": foreign_keys
        }

    return schema


# ==========================================================
# Table-Level Schema
# ==========================================================

def get_table_schemas():
    """
    Convert the PostgreSQL schema into independent
    table-level documents.

    This is useful for ChromaDB because each table can
    be indexed and retrieved independently.

    Returns:
        dict:
            {
                "orders": "Table: orders ...",
                "customers": "Table: customers ...",
                ...
            }
    """

    schema = get_schema()

    table_schemas = {}

    for table_name, table_info in schema.items():

        lines = [
            f"Table: {table_name}",
            "",
            "Columns:"
        ]

        # --------------------------------------------------
        # Columns
        # --------------------------------------------------

        for column in table_info["columns"]:

            lines.append(
                f"- {column['name']} "
                f"({column['type']})"
            )

        # --------------------------------------------------
        # Relationships
        # --------------------------------------------------

        foreign_keys = table_info["foreign_keys"]

        if foreign_keys:

            lines.append("")
            lines.append("Relationships:")

            for fk in foreign_keys:

                source_columns = ", ".join(
                    fk["column"]
                )

                target_columns = ", ".join(
                    fk["references_column"]
                )

                lines.append(
                    f"- {source_columns} → "
                    f"{fk['references_table']}."
                    f"{target_columns}"
                )

        table_schemas[table_name] = "\n".join(lines)

    return table_schemas


# ==========================================================
# Business Vocabulary
# ==========================================================

BUSINESS_TERM_MAPPING = {

    "revenue": [
        "price",
        "quantity",
        "order",
        "orders"
    ],

    "sales": [
        "price",
        "quantity",
        "order",
        "orders"
    ],

    "customer": [
        "customer",
        "customers"
    ],

    "customers": [
        "customer",
        "customers"
    ],

    "product": [
        "product",
        "products"
    ],

    "products": [
        "product",
        "products"
    ],

    "region": [
        "region"
    ],

    "category": [
        "category"
    ],

    "date": [
        "date",
        "order_date"
    ],

    "monthly": [
        "date",
        "order_date"
    ],

    "month": [
        "date",
        "order_date"
    ],

    "yearly": [
        "date",
        "order_date"
    ],

    "year": [
        "date",
        "order_date"
    ]
}


# ==========================================================
# Targeted PostgreSQL Schema Retrieval
# ==========================================================

def get_relevant_schema(search_terms, max_tables=8):
    """
    Retrieve only potentially relevant schema information
    directly from PostgreSQL metadata.

    This function is intended as a FALLBACK when ChromaDB
    cannot retrieve sufficient schema context.

    It does NOT return the complete database schema.

    Args:
        search_terms:
            Terms extracted from the user's question.

        max_tables:
            Maximum number of tables returned.

    Returns:
        Compact schema string.
    """

    table_schemas = get_table_schemas()

    if not table_schemas:
        return ""

    # ------------------------------------------------------
    # Expand business terms
    # ------------------------------------------------------

    expanded_terms = set()

    for term in search_terms:

        term = str(term).lower().strip()

        if not term:
            continue

        expanded_terms.add(term)

        related_terms = BUSINESS_TERM_MAPPING.get(
            term,
            []
        )

        expanded_terms.update(
            related_terms
        )

    # ------------------------------------------------------
    # Score tables
    # ------------------------------------------------------

    table_scores = []

    for table_name, table_schema in table_schemas.items():

        searchable_text = (
            table_name.lower()
            + " "
            + table_schema.lower()
        )

        score = 0

        for term in expanded_terms:

            if term in searchable_text:

                # Exact table-name match is stronger.
                if term == table_name.lower():
                    score += 5

                # Column/table semantic match.
                else:
                    score += 1

        if score > 0:

            table_scores.append(
                (
                    score,
                    table_name,
                    table_schema
                )
            )

    # ------------------------------------------------------
    # Sort by relevance
    # ------------------------------------------------------

    table_scores.sort(
        key=lambda item: item[0],
        reverse=True
    )

    # ------------------------------------------------------
    # Keep only relevant tables
    # ------------------------------------------------------

    selected_tables = table_scores[:max_tables]

    if not selected_tables:
        return ""

    return "\n\n".join(
        table_schema
        for _, _, table_schema in selected_tables
    )
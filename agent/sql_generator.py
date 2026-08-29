import os
import re

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq


load_dotenv()


# ==========================================================
# LLM
# ==========================================================

def get_llm():
    return ChatGroq(
        model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        ),
        temperature=0,
        groq_api_key=os.getenv("GROQ_API_KEY"),
    )


# ==========================================================
# SQL CLEANING
# ==========================================================

def clean_sql(sql: str) -> str:
    """
    Clean common formatting mistakes produced by an LLM.
    """

    if not sql:
        raise ValueError("LLM returned empty SQL.")

    sql = sql.strip()

    # Remove markdown code fences
    sql = re.sub(
        r"^```(?:sql)?\s*",
        "",
        sql,
        flags=re.IGNORECASE
    )

    sql = re.sub(
        r"\s*```$",
        "",
        sql
    )

    # Remove common SQL prefix
    sql = re.sub(
        r"^SQL\s*:\s*",
        "",
        sql,
        flags=re.IGNORECASE
    )

    # Remove trailing semicolon
    sql = sql.rstrip(";").strip()

    return sql


# ==========================================================
# SQL VALIDATION
# ==========================================================

def validate_sql(sql: str) -> str:
    """
    Basic safety validation before SQL reaches PostgreSQL.

    This is not a complete SQL parser. It ensures that the
    generated query is a single read-only SQL statement.
    """

    if not sql:
        raise ValueError("Generated SQL is empty.")

    normalized = sql.strip().lower()

    # ------------------------------------------------------
    # Must be SELECT or WITH
    # ------------------------------------------------------

    if not re.match(r"^(select|with)\b", normalized):
        raise ValueError(
            "Generated SQL must be a SELECT query."
        )

    # ------------------------------------------------------
    # Reject dangerous SQL operations
    # ------------------------------------------------------

    forbidden_patterns = [
        r"\binsert\b",
        r"\bupdate\b",
        r"\bdelete\b",
        r"\bdrop\b",
        r"\balter\b",
        r"\btruncate\b",
        r"\bcreate\b",
        r"\bgrant\b",
        r"\brevoke\b",
        r"\bmerge\b",
    ]

    for pattern in forbidden_patterns:

        if re.search(pattern, normalized):
            raise ValueError(
                "Generated SQL contains a forbidden SQL operation."
            )

    # ------------------------------------------------------
    # Prevent multiple statements
    # ------------------------------------------------------

    if ";" in sql:
        raise ValueError(
            "Only one SQL statement is allowed."
        )

    # ------------------------------------------------------
    # FROM clause
    # ------------------------------------------------------

    if not re.search(r"\bfrom\b", normalized):
        raise ValueError(
            "Generated SQL must contain a FROM clause."
        )

    return sql


# ==========================================================
# SQL GENERATION
# ==========================================================

def generate_sql(
    user_query: str,
    schema_info: str
) -> str:

    if not user_query or not user_query.strip():
        raise ValueError(
            "User query cannot be empty."
        )

    if not schema_info or not schema_info.strip():
        raise ValueError(
            "No relevant database schema was provided."
        )

    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
You are the SQL generation engine for a Business Intelligence application.

Convert the user's business question into EXACTLY ONE executable PostgreSQL
SELECT query.

SCHEMA
------
Use ONLY tables, columns, and relationships present in the supplied schema.
Never invent database objects.

BUSINESS METRICS
----------------
Revenue / sales = price * quantity.

Total revenue:
SUM(price * quantity)

Do not use cost_price as revenue.

SQL SAFETY
----------
- Return exactly ONE read-only SQL query.
- SELECT queries and CTEs beginning with WITH are allowed.
- Subqueries and JOINs are allowed.
- Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE,
  GRANT, REVOKE, or MERGE.
- Never generate multiple SQL statements.
- No comments.
- No markdown.
- No explanation.
- Return ONLY executable SQL.

QUESTION HANDLING
-----------------
Answer exactly what the user asks.

Include every dimension and metric required to answer the question.
Do not return unnecessary columns.

For ranking:
- top / highest → DESC
- bottom / lowest → ASC

For aggregations, GROUP BY the requested dimension.

For time-series queries, preserve chronological order.

FOLLOW-UP QUESTIONS
-------------------
The application resolves references from previous questions before
calling the SQL generator.

Therefore, use the CURRENT USER QUESTION exactly as provided.

Do not invent unresolved values.

AVERAGES AND DERIVED METRICS
----------------------------
When explicitly requested, calculate analytical metrics in SQL, including:

- above/below average
- percentage difference
- percentage of total
- variance
- ratios
- contribution/share

For percentage difference from an average:

((metric - average_metric) / NULLIF(average_metric, 0)) * 100

If the user explicitly requests a derived metric, include it in the
final SELECT.

GROWTH
------
For year-over-year revenue growth, return the underlying revenue values.

The application calculates the final growth percentage separately.

Do not calculate the final YoY growth percentage in SQL unless the
user explicitly asks for a different calculation.

RESULT COMPLETENESS
-------------------
If the user asks to identify entities based on a metric, return both
the entity and the metric.

Examples:

"Which region had the lowest sales?"

Return:

region + sales

"Which categories generated the highest revenue?"

Return:

category + revenue

"Show regions below average sales and their percentage difference
from average."

Return:

region + sales + percentage_difference

Do not calculate a metric and then omit it from the final SELECT.

VALIDATION
----------
Before returning SQL, verify:

1. All tables exist in the supplied schema.
2. All columns exist in the supplied schema.
3. Required filters are applied.
4. Aggregations are correct.
5. GROUP BY is correct.
6. Requested metrics are included.
7. The query is one read-only SQL statement.

Return ONLY the SQL query.
"""
        ),
        (
            "human",
            """
RELEVANT DATABASE SCHEMA:

{schema}

CURRENT USER QUESTION:

{question}
"""
        )
    ])

    chain = prompt | llm | StrOutputParser()

    result = chain.invoke({
        "schema": schema_info,
        "question": user_query
    })

    sql = clean_sql(result)

    sql = validate_sql(sql)

    return sql
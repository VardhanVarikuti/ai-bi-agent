from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        groq_api_key=os.getenv("GROQ_API_KEY"),
    )

def generate_sql(user_query: str, schema_info: str) -> str:
    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system",
        """You are a PostgreSQL expert.

        STRICT RULES:
        - Always include a FROM clause.
        - Never omit table names.
        - Only use these tables: customers, products, orders.
        - Never compute growth percentages directly.
        - Only return valid PostgreSQL SQL.
        - Generate exactly ONE valid PostgreSQL SELECT query.
        - Do not generate multiple queries.
        - No comments.
        - No explanation.
        - No markdown.
        - Output must be executable SQL.
        - All ID columns (customer_id, product_id, order_id) are strings (UUIDs). When filtering by these IDs, always wrap the value in single quotes and treat them as text, never as integers.
        """),
        ("human", "Schema:\n{schema}\n\nQuestion:\n{question}")
    ])

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "schema": schema_info,
        "question": user_query
    })
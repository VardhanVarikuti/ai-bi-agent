import streamlit as st
import re
import pandas as pd

from agent.sql_generator import generate_sql
from agent.db import run_query, get_schema
from analytics.kpi import compute_growth
from analytics.charts import generate_chart
from analytics.insights import generate_insight
from memory.vector_store import retrieve_context, store_interaction
from agent.intent_classifier import classify_intent


if "query_state" not in st.session_state:
    st.session_state.query_state = {}

if "query_history" not in st.session_state:
    st.session_state.query_history = []

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="AI BI Agent",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI-Powered Business Intelligence Agent")
st.markdown("Ask business questions in natural language.")

@st.cache_resource
def load_schema():
    return get_schema()

schema = load_schema()

# -----------------------------
# Sidebar - Query History
# -----------------------------
st.sidebar.title("🧠 Query History")

if st.session_state.query_history:
    for i, item in enumerate(reversed(st.session_state.query_history)):
        st.sidebar.markdown(f"**Q{i+1}:** {item['question']}")
else:
    st.sidebar.write("No queries yet.")

if st.sidebar.button("🗑 Clear History"):
    st.session_state.query_history = []

# -----------------------------
# Input Box
# -----------------------------
query = st.text_input("Ask a question:")

# -----------------------------
# Main Logic
# -----------------------------
if query:

    context = retrieve_context(query)

    intent = classify_intent(query, context)

    if intent == "conversational":
        st.write("👋 Hello! I’m your AI BI Assistant.")
        st.markdown("""
    You can ask me:
    - Show revenue by region  
    - Compare 2017 and 2018 revenue  
    - Show monthly sales trend  
    """)
        st.stop()

    with st.spinner("Analyzing data..."):

        years = re.findall(r"\b(20\d{2})\b", query)

        # ----------------------------------------------------------
        # Resolve structured year references (e.g., "that year")
        # ----------------------------------------------------------
        if "that year" in query.lower() and "year" in st.session_state.query_state:
            resolved_year = st.session_state.query_state["year"]
            query = query.lower().replace("that year", str(resolved_year))

        # Extract years again after possible replacement
        years = re.findall(r"\b(20\d{2})\b", query)

        # Store latest year in structured state
        if years:
            st.session_state.query_state["year"] = int(years[-1])


        # ==========================================================
        # GROWTH OVERRIDE LOGIC (Deterministic KPI Computation)
        # ==========================================================
        if "growth" in query.lower() and len(years) == 2:

            year1 = int(years[0])
            year2 = int(years[1])

            sql = f"""
            SELECT 
                EXTRACT(YEAR FROM order_date) AS year,
                SUM(price * quantity) AS revenue
            FROM orders
            WHERE EXTRACT(YEAR FROM order_date) IN ({year1}, {year2})
            GROUP BY year
            ORDER BY year;
            """

            try:
                df = run_query(sql)
            except Exception as e:
                st.error("Query execution failed.")
                st.stop()

            if df.empty:
                st.warning("No data returned for this query.")
            else:
                growth = compute_growth(df, year1, year2)

                col1, col2 = st.columns(2)

                col1.metric("Revenue Growth", f"{growth}%")
                col2.dataframe(df, use_container_width=True)

                fig = generate_chart(df)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)

        # ==========================================================
        # DEFAULT PATH (LLM → SQL → Chart/KPI)
        # ==========================================================
        else:

            sql = generate_sql(query, schema)
            df = run_query(sql)

            if df.empty:
                st.warning("No data returned for this query.")

            elif len(df) == 1 and len(df.columns) == 1:
                value = df.iloc[0, 0]

                # Format nicely
                if isinstance(value, (int, float)):
                    st.metric(df.columns[0], f"{value:,.2f}")
                else:
                    st.metric(df.columns[0], value)

            else:
                fig = generate_chart(df)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)

                st.dataframe(df, use_container_width=True)

        # ==========================================================
        # SQL PREVIEW TOGGLE
        # ==========================================================
        with st.expander("🔎 Show Generated SQL"):
            st.code(sql, language="sql")

        # ==========================================================
        # EXECUTIVE SUMMARY
        # ==========================================================
        if not df.empty:
            st.divider()
            st.subheader("📈 Executive Summary")

            insight = generate_insight(query, df)
            st.markdown(insight)

            # Store interaction in vector memory
            store_interaction(query, sql, insight)

            # Store in sidebar history
            st.session_state.query_history.append({
                "question": query,
                "sql": sql
            })

        else:
            st.warning("No data returned for this query.")
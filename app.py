import re

import streamlit as st

from agent.sql_generator import generate_sql
from agent.db import run_query, get_relevant_schema
from analytics.kpi import compute_growth
from analytics.charts import generate_chart
from analytics.insights import generate_insight

from memory.vector_store import (
    retrieve_context,
    store_interaction,
    create_vector_store
)

from memory.schema_store import (
    sync_schema,
    retrieve_schema
)

from agent.intent_classifier import classify_intent


# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="AI BI Agent",
    page_icon="📊",
    layout="wide"
)


# ==========================================================
# SESSION STATE INITIALIZATION
# ==========================================================

if "query_state" not in st.session_state:
    st.session_state.query_state = {}

if "query_history" not in st.session_state:
    st.session_state.query_history = []

if "last_processed_query" not in st.session_state:
    st.session_state.last_processed_query = None


# ==========================================================
# SESSION-LEVEL VECTOR STORE
# ==========================================================

if "vector_store" not in st.session_state:
    st.session_state.vector_store = create_vector_store()


# ==========================================================
# SCHEMA INITIALIZATION
# ==========================================================

@st.cache_resource
def initialize_schema():
    """
    Synchronize the live PostgreSQL schema with ChromaDB.

    PostgreSQL is the source of truth.
    ChromaDB is the semantic schema index.
    """

    return sync_schema()


try:

    schema_count = initialize_schema()

except Exception as e:

    schema_count = 0

    st.error(
        "Unable to initialize the database schema."
    )

    with st.expander(
        "Database initialization error"
    ):
        st.code(str(e))

    st.stop()


# ==========================================================
# HEADER
# ==========================================================

st.title(
    "AI-Powered Business Intelligence Assistant"
)

st.markdown(
    "Ask business questions in natural language."
)


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.title(
    "🧠 Query History"
)


if st.session_state.query_history:

    for i, item in enumerate(
        reversed(st.session_state.query_history)
    ):

        st.sidebar.markdown(
            f"**Q{i + 1}:** {item['question']}"
        )

else:

    st.sidebar.write(
        "No queries yet."
    )


# ==========================================================
# CLEAR CONVERSATION
# ==========================================================

if st.sidebar.button(
    "🗑 Clear Conversation"
):

    # Clear sidebar history
    st.session_state.query_history = []

    # Clear structured conversation state
    st.session_state.query_state = {}

    # Reset processed query
    st.session_state.last_processed_query = None

    # Create a fresh session-only vector store
    st.session_state.vector_store = (
        create_vector_store()
    )

    st.rerun()


# ==========================================================
# DATABASE INFORMATION
# ==========================================================

with st.sidebar.expander(
    "🗄 Database Info"
):

    st.write(
        f"Schema tables indexed: **{schema_count}**"
    )


# ==========================================================
# SCHEMA RESOLUTION
# ==========================================================

def resolve_schema(query):

    """
    Resolve only the database schema required for a question.

    Priority:

        1. ChromaDB semantic retrieval
        2. Targeted PostgreSQL metadata fallback

    The complete database schema is never sent to the LLM.
    """

    if not query or not query.strip():

        return None, None


    # ------------------------------------------------------
    # 1. Try ChromaDB semantic retrieval
    # ------------------------------------------------------

    schema_context = retrieve_schema(
        query.strip(),
        n_results=5
    )

    if (
        schema_context
        and schema_context.strip()
    ):

        return (
            schema_context.strip(),
            "chroma"
        )


    # ------------------------------------------------------
    # 2. Extract meaningful search terms
    # ------------------------------------------------------

    stop_words = {

        "how", "many", "much", "what",
        "which", "who",

        "show", "give", "tell",
        "me",

        "do", "does", "did",
        "we", "have", "has",

        "the", "a", "an",

        "is", "are", "was", "were",

        "for", "of", "in",
        "on", "by", "to",
        "from",

        "and", "or", "with",

        "that", "this",
        "those", "these",

        "their", "there",
        "same",

        "please", "can", "you"
    }


    search_terms = [

        term

        for term in re.findall(
            r"[a-zA-Z_]+",
            query.lower()
        )

        if term not in stop_words
    ]


    # ------------------------------------------------------
    # 3. PostgreSQL metadata fallback
    # ------------------------------------------------------

    schema_context = get_relevant_schema(

        search_terms,

        max_tables=8
    )


    if (
        schema_context
        and schema_context.strip()
    ):

        return (

            schema_context.strip(),

            "postgres"
        )


    # ------------------------------------------------------
    # 4. Nothing found
    # ------------------------------------------------------

    return None, None


# ==========================================================
# USER INPUT
# ==========================================================

query = st.text_input(
    "Ask a question:"
)

submit_query = st.button(
    "Analyze"
)


# ==========================================================
# MAIN PIPELINE
# ==========================================================

if submit_query and query.strip():

    # ------------------------------------------------------
    # Preserve original query
    # ------------------------------------------------------

    original_query = query.strip()


    # ------------------------------------------------------
    # Retrieve session conversation context
    # ------------------------------------------------------

    conversation_context = retrieve_context(

        st.session_state.vector_store,

        original_query
    )


    # ------------------------------------------------------
    # Intent classification
    # ------------------------------------------------------

    try:

        intent = classify_intent(

            original_query,

            conversation_context
        )

    except Exception as e:

        st.error(
            "Unable to determine the query intent."
        )

        with st.expander(
            "Intent classification error"
        ):

            st.code(
                str(e)
            )

        st.stop()


    # ======================================================
    # CONVERSATIONAL QUERY
    # ======================================================

    if intent == "conversational":

        st.write(
            "👋 Hello! I'm your AI BI Assistant."
        )

        st.markdown(
            """
I can help you analyze the business data.

Try questions like:

- Show revenue by region
- What is total revenue?
- Show monthly revenue trend
- Compare 2017 and 2018 revenue
- Which region had the lowest sales in 2018?
- Show top 5 product categories by revenue
            """
        )

        st.session_state.last_processed_query = (
            original_query
        )

        st.stop()


    # ======================================================
    # ANALYTICAL QUERY
    # ======================================================

    with st.spinner(
        "Analyzing data..."
    ):


        # --------------------------------------------------
        # Resolve conversational references
        # --------------------------------------------------

        resolved_query = original_query

        lower_query = original_query.lower()


        # --------------------------------------------------
        # Resolve "that year"
        # --------------------------------------------------

        if (

            "that year" in lower_query

            and

            "year"
            in st.session_state.query_state

        ):

            resolved_year = (

                st.session_state.query_state[
                    "year"
                ]
            )


            resolved_query = re.sub(

                r"\bthat year\b",

                str(resolved_year),

                resolved_query,

                flags=re.IGNORECASE
            )


        # --------------------------------------------------
        # Extract years
        # --------------------------------------------------

        years = re.findall(

            r"\b(20\d{2})\b",

            resolved_query
        )


        # --------------------------------------------------
        # Store latest year
        # --------------------------------------------------

        if years:

            st.session_state.query_state[
                "year"
            ] = int(years[-1])


        # ==================================================
        # SCHEMA RETRIEVAL
        # ==================================================

        schema_context, schema_source = (

            resolve_schema(
                resolved_query
            )
        )


        # --------------------------------------------------
        # Stop if schema cannot be resolved
        # --------------------------------------------------

        if not schema_context:

            st.error(
                "I couldn't identify the relevant "
                "database schema for this question. "
                "Please try rephrasing your question."
            )

            st.stop()


        # --------------------------------------------------
        # PostgreSQL fallback information
        # --------------------------------------------------

        if schema_source == "postgres":

            st.caption(
                "ℹ️ Schema retrieved using PostgreSQL "
                "metadata fallback."
            )


        # ==================================================
        # GROWTH OVERRIDE
        # ==================================================

        if (

            "growth"
            in resolved_query.lower()

            and

            len(years) == 2

        ):

            year1 = int(
                years[0]
            )

            year2 = int(
                years[1]
            )


            sql = f"""
SELECT
    EXTRACT(YEAR FROM order_date) AS year,
    SUM(price * quantity) AS revenue
FROM orders
WHERE EXTRACT(YEAR FROM order_date)
      IN ({year1}, {year2})
GROUP BY year
ORDER BY year
"""


            # ------------------------------------------------
            # Execute growth query
            # ------------------------------------------------

            try:

                df = run_query(
                    sql
                )

            except Exception as e:

                st.error(
                    "Query execution failed."
                )

                with st.expander(
                    "🔎 Show Generated SQL"
                ):

                    st.code(
                        sql,
                        language="sql"
                    )

                st.error(
                    str(e)
                )

                st.stop()


            # ------------------------------------------------
            # Display growth result
            # ------------------------------------------------

            if df.empty:

                st.warning(
                    "No data returned for this query."
                )

            else:

                growth = compute_growth(

                    df,

                    year1,

                    year2
                )


                col1, col2 = st.columns(
                    2
                )


                col1.metric(

                    "Revenue Growth",

                    f"{growth}%"
                )


                col2.dataframe(

                    df,

                    use_container_width=True
                )


                fig = generate_chart(
                    df
                )


                if fig:

                    st.plotly_chart(

                        fig,

                        use_container_width=True
                    )


        # ==================================================
        # DEFAULT SQL GENERATION
        # ==================================================

        else:

            try:

                sql = generate_sql(

                    resolved_query,

                    schema_context
                )

            except Exception as e:

                st.error(
                    "SQL generation failed."
                )

                with st.expander(
                    "SQL generation error"
                ):

                    st.code(
                        str(e)
                    )

                st.stop()


            # ------------------------------------------------
            # Execute SQL
            # ------------------------------------------------

            try:

                df = run_query(
                    sql
                )

            except Exception as e:

                st.error(
                    "The generated SQL could not be executed."
                )

                with st.expander(
                    "🔎 Show Generated SQL"
                ):

                    st.code(

                        sql,

                        language="sql"
                    )

                st.error(
                    str(e)
                )

                st.stop()


            # ==================================================
            # DISPLAY RESULT
            # ==================================================

            if df.empty:

                st.warning(
                    "No data returned for this query."
                )


            # --------------------------------------------------
            # Single KPI
            # --------------------------------------------------

            elif (

                len(df) == 1

                and

                len(df.columns) == 1

            ):

                value = df.iloc[
                    0,
                    0
                ]


                if isinstance(
                    value,
                    (int, float)
                ):

                    st.metric(

                        df.columns[0],

                        f"{value:,.2f}"
                    )

                else:

                    st.metric(

                        df.columns[0],

                        str(value)
                    )


            # --------------------------------------------------
            # Chart + Data
            # --------------------------------------------------

            else:

                fig = generate_chart(
                    df
                )


                if fig:

                    st.plotly_chart(

                        fig,

                        use_container_width=True
                    )


                st.dataframe(

                    df,

                    use_container_width=True
                )


        # ==================================================
        # SQL PREVIEW
        # ==================================================

        with st.expander(
            "🔎 Show Generated SQL"
        ):

            st.code(

                sql,

                language="sql"
            )


        # ==================================================
        # EXECUTIVE SUMMARY
        # ==================================================

        if not df.empty:

            st.divider()

            st.subheader(
                "📈 Executive Summary"
            )


            # ------------------------------------------------
            # Generate insight
            # ------------------------------------------------

            try:

                insight = generate_insight(

                    resolved_query,

                    df
                )

                st.markdown(
                    insight
                )

            except Exception as e:

                insight = (
                    "Unable to generate an executive "
                    "summary for this result."
                )

                st.warning(
                    f"Insight generation failed: {e}"
                )


            # ------------------------------------------------
            # Store interaction in session memory
            # ------------------------------------------------

            try:

                store_interaction(

                    st.session_state.vector_store,

                    original_query,

                    sql,

                    insight
                )

            except Exception as e:

                st.warning(
                    f"Unable to store conversation memory: {e}"
                )


            # ------------------------------------------------
            # Store query history
            # ------------------------------------------------

            st.session_state.query_history.append(

                {

                    "question": original_query,

                    "resolved_question": resolved_query,

                    "sql": sql
                }
            )


    # ======================================================
    # MARK QUERY AS PROCESSED
    # ======================================================

    st.session_state.last_processed_query = (
        original_query
    )
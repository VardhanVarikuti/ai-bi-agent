# 🚀 AI-Powered Business Intelligence Agent

An AI-powered Business Intelligence application that allows users to ask business questions in natural language and receive data-driven answers from a PostgreSQL database.

The system uses an LLM to translate natural-language questions into SQL, retrieves only the relevant database schema, executes the query, visualizes the results, and generates concise business insights.

---

## 🎯 Project Overview

Traditional business analysis often requires users to understand SQL and database structures.

This project provides a natural-language interface for querying business data.

Users can ask questions such as:

- "Show revenue by region"
- "Compare 2017 and 2018 revenue"
- "Show monthly revenue trends"
- "Which region had the lowest sales in 2018?"
- "Show regions below average sales"

The application converts these questions into SQL and presents the results through tables, charts, KPIs, and executive summaries.

---

## 🔥 Key Features

### 🧠 Natural Language to SQL

- Converts business questions into PostgreSQL queries.
- Uses dynamically retrieved database schema.
- Generates a single read-only SQL query.
- Supports aggregations, filtering, grouping, ranking, joins, subqueries, and CTEs.
- Handles analytical queries such as comparisons and average-based analysis.

### 🗄️ Dynamic Schema Retrieval

The database schema is extracted directly from PostgreSQL.

Instead of sending the entire database schema to the LLM, schema information is stored in ChromaDB and relevant tables are retrieved based on the user's question.

PostgreSQL remains the source of truth for the database structure.

### 💬 Conversational Query Support

The application supports follow-up questions by resolving references from previous queries, such as:

- "that year"
- "that region"
- "same category"
- "there"

### 🧭 Intent Classification

The application distinguishes between conversational and analytical queries, preventing unnecessary database operations for general conversation.

### 📊 Dynamic Visualization

Query results are automatically analyzed to select an appropriate visualization.

Supported visualizations include:

- Bar charts
- Horizontal bar charts
- Line charts
- Yearly trends
- Monthly trends
- KPI-style metrics

### 📈 Executive Insights

After retrieving the data, the application uses the LLM to generate concise business insights based on query results.

### 🗂️ Query History

The Streamlit sidebar maintains recent queries during the session for easy reference.

### 🔐 SQL Safety & Validation

Generated SQL passes through a validation layer before reaching PostgreSQL.

The validation layer:

- Allows read-only queries.
- Rejects destructive SQL operations.
- Prevents multiple SQL statements.
- Cleans common LLM formatting issues.
- Requires a valid query structure.

---

## 🏗️ System Architecture

```text
                    User Question
                         │
                         ▼
                 Intent Classifier
                         │
                         ▼
                Query Resolution
                         │
              ┌──────────┴──────────┐
              ▼                     ▼
      Conversation Memory     Schema Retrieval
              │                     │
              │                ChromaDB
              │                     │
              └──────────┬──────────┘
                         ▼
                   SQL Generator
                         │
                         ▼
                   SQL Validation
                         │
                         ▼
                    PostgreSQL
                         │
                         ▼
                    Query Result
                         │
              ┌──────────┼──────────┐
              ▼          ▼          ▼
            Charts      KPIs     Data Table
                         │
                         ▼
                  Insight Generator
                         │
                         ▼
                Executive Summary
```

---

## 🛠️ Tech Stack

- **Python** – Application development
- **PostgreSQL** – Business data storage
- **SQLAlchemy** – Database connectivity and schema inspection
- **Pandas** – Query result processing
- **Streamlit** – User interface
- **LangChain** – LLM workflow and prompt management
- **Groq** – LLM inference
- **ChromaDB** – Vector storage for schema and conversational memory
- **Plotly** – Interactive data visualization

---

## 📂 Project Structure

```text
ai-bi-agent/
│
├── app.py
├── requirements.txt
├── README.md
├── .env
│
├── agent/
│   ├── db.py
│   ├── sql_generator.py
│   └── intent_classifier.py
│
├── analytics/
│   ├── charts.py
│   ├── insights.py
│   └── kpi.py
│
└── memory/
    ├── vector_store.py
    └── schema_store.py
```

---

## 📦 Module Overview

### `app.py`

Main Streamlit application responsible for user interaction, query workflow, history, intent handling, schema/context retrieval, SQL execution, visualization, and insights.

### `agent/db.py`

Handles PostgreSQL connectivity, query execution, and live database schema inspection including tables, columns, data types, and relationships.

### `agent/sql_generator.py`

Handles Groq LLM configuration, natural-language-to-SQL generation, SQL cleaning, and read-only SQL validation.

### `agent/intent_classifier.py`

Classifies user input as conversational or analytical.

### `memory/schema_store.py`

Synchronizes PostgreSQL schema metadata with ChromaDB and retrieves only schema information relevant to the user's question.

### `memory/vector_store.py`

Stores and retrieves previous interactions to support conversational follow-up questions.

### `analytics/charts.py`

Generates appropriate Plotly visualizations based on the structure of query results.

### `analytics/kpi.py`

Contains deterministic KPI calculations, such as revenue growth between periods.

### `analytics/insights.py`

Uses the LLM to generate concise business-oriented insights from query results.

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/VardhanVarikuti/ai-bi-agent.git
cd ai-bi-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

DATABASE_URL=postgresql+psycopg2://username:password@localhost:5432/ai_bi_agent
```

### 5. Start PostgreSQL

Make sure PostgreSQL is running and the configured database exists.

The application reads the database schema directly from PostgreSQL when synchronizing schema metadata.

### 6. Run the Application

```bash
streamlit run app.py
```

---

## 💡 Example Queries

```text
Show revenue by region
```

```text
Compare 2017 and 2018 revenue
```

```text
Show monthly revenue trend
```

```text
Which region had the lowest sales in 2018?
```

```text
Show regions below average sales
```

```text
Show regions below average sales and their percentage difference from average
```

Follow-up example:

```text
Which region had the lowest sales in 2018?
```

Then:

```text
What was the revenue in that region?
```

---

## 🚧 Current Scope

The current system focuses on:

- Natural-language business analysis
- PostgreSQL querying
- Dynamic schema retrieval
- Conversational context
- Automated visualization
- KPI calculations
- Business insight generation

The architecture is designed so additional analytical capabilities and database schemas can be added without hardcoding the database structure into the SQL generation logic.

---

## 👨‍💻 Author

**Vardhan Varikuti**

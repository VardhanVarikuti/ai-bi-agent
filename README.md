# 🚀 AI-Powered Business Intelligence Assistant

An AI-driven Business Intelligence system that converts natural language business queries into validated SQL, executes them on PostgreSQL, generates interactive dashboards, and produces executive-ready insights.

This tool enables non-technical stakeholders to analyze KPIs, revenue trends, and regional performance without writing SQL.

---

## 🎯 Business Objective

Traditional BI reporting requires technical expertise and manual SQL queries.  
This project automates that process by allowing users to:

- Ask questions in natural language
- Automatically generate SQL
- Retrieve data from PostgreSQL
- Visualize KPIs dynamically
- Generate executive summaries
- Maintain conversational context across queries

---

## 🔥 Key Features

### 🧠 Natural Language to SQL
- Converts business questions into structured PostgreSQL queries
- Schema-aware SQL generation
- SQL preview toggle for transparency

### 📊 Dynamic KPI & Dashboard Generation
- Revenue KPIs
- Growth percentage computation
- Regional performance
- Category analysis
- Monthly & yearly trends
- Line charts, bar charts, KPI cards (Plotly)

### 🔄 Conversational Context Support
- Understands follow-up queries like:
  - "In that year"
  - "Which region had the lowest sales?"
- Uses vector database (ChromaDB) for memory

### 🧭 Intent Classification
- Distinguishes between:
  - Conversational queries
  - Analytical queries
- Prevents accidental SQL execution for greetings

### 📈 Executive Summary Generation
- Automatically generates concise business insights
- Stakeholder-ready narrative output

### 🗂 Query History Sidebar
- Tracks previously asked questions
- Enables fast reference

### 🔐 Safe SQL Execution
- Enforces single-query generation
- Prevents multi-query injection
- Controlled execution pipeline

---

## 🏗 System Architecture

User Query  
→ Intent Classifier  
→ Context Retrieval (Vector Memory)  
→ SQL Generator (LLM)  
→ PostgreSQL Execution  
→ Chart Engine (Plotly)  
→ KPI Layer  
→ Executive Summary Generator  
→ Store Interaction in Memory  

---

## 🛠 Tech Stack

- **Python**
- **PostgreSQL**
- **Streamlit**
- **LangChain**
- **ChromaDB (Vector Memory)**
- **Plotly**
- **Pandas**
- **SQLAlchemy**

---

## 📂 Project Structure
```text
ai-bi-agent/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    │
    ├── agent/
    │   ├── sql_generator.py
    │   ├── intent_classifier.py
    │   ├── db.py
    │
    ├── analytics/
    │   ├── charts.py
    │   ├── insights.py
    │   ├── kpi.py
    │
    ├── memory/
    │   ├── vector_store.py
```

## ⚙️ Installation & Setup

### 1️⃣ Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-bi-agent.git
cd ai-bi-agent
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
```
### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```
### 4️⃣ Configure Environment Variables

```bash
GROQ_API_KEY=your_api_key_here
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/your_db
```
### 5️⃣ Run Application
```bash
streamlit run app.py
```

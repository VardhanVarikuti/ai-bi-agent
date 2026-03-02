from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agent.sql_generator import get_llm


def generate_insight(user_query, df):

    llm = get_llm()

    preview = df.head(10).to_string(index=False)

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         """You are a senior business analyst.

Based on the user question and the data provided,
write 3-4 concise business insights.

Focus on:
- trends
- top performers
- anomalies
- comparisons
- growth patterns

Do not restate the raw data.
Provide analytical commentary.
Keep it professional.
"""),
        ("human",
         f"""User Question:
{user_query}

Data Preview:
{preview}
""")
    ])

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({})
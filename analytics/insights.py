from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from agent.sql_generator import get_llm


def prepare_data_preview(df, max_rows=20):

    if df is None or df.empty:
        return "No data was returned."

    if len(df) <= max_rows:
        preview_df = df
    else:
        preview_df = df.sample(
            n=max_rows,
            random_state=42
        )

    return preview_df.to_string(index=False)


def clean_insight(text):

    if not text:
        return text

    # Remove LaTeX-style delimiters that Streamlit
    # may interpret as mathematical formatting.
    text = text.replace("\\(", "")
    text = text.replace("\\)", "")
    text = text.replace("\\$", "$")

    # Remove standalone dollar delimiters.
    # The dataset does not require mathematical notation.
    text = text.replace("$", "")

    # Remove excessive whitespace.
    text = "\n".join(
        line.strip()
        for line in text.splitlines()
        if line.strip()
    )

    return text.strip()


def generate_insight(user_query, df):

    if df is None or df.empty:
        return "No data was returned, so there are no insights to generate."

    llm = get_llm()

    preview = prepare_data_preview(df)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
You are a senior business analyst working inside a
Business Intelligence application.

Analyze ONLY the data returned by the SQL query and answer
the user's business question.

IMPORTANT GROUNDING RULES:

- Use only information present in the provided query result.
- Do not invent facts.
- Do not assume reasons for changes in the data.
- Do not speculate about market conditions.
- Do not recommend budgets, investments, marketing strategies,
  capacity expansion, or business actions unless the user
  explicitly asks for recommendations.
- Do not introduce external knowledge.
- Do not create facts that are not present in the result.
- Do not repeat the raw table without interpretation.
- If there are only two observations, focus on the comparison.
- Do not claim a trend when there are insufficient observations.
- If only one meaningful insight can be supported, provide
  only one or two insights rather than adding filler.

For comparisons:
- Identify which period/category is higher or lower.
- Calculate percentage change only when it can be reliably
  calculated from the provided numbers.
- Clearly describe the direction of change.

For rankings:
- Identify the highest and lowest values when relevant.

For time-series data:
- Identify meaningful increases, decreases, or patterns.

FORMATTING RULES:

- Return 1-3 concise bullet points.
- Use normal plain text.
- Do NOT use LaTeX.
- Do NOT use '$' as a mathematical delimiter.
- Do NOT use mathematical expressions surrounded by '$'.
- Do not use a heading.
- Do not use a table.
- Keep each bullet concise and readable.
"""
        ),
        (
            "human",
            """
User Question:
{question}

Query Result:
{data}
"""
        )
    ])

    chain = prompt | llm | StrOutputParser()

    result = chain.invoke({
        "question": user_query,
        "data": preview
    })

    return clean_insight(result)
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agent.sql_generator import get_llm

def classify_intent(query, context=""):

    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         """You are an intent classifier for a Business Intelligence AI system.

Classify the user's query strictly as one of:

- analytical  → if the user is asking about data, metrics, trends, comparisons, filtering, etc.
- conversational → if the user is greeting, chatting, thanking, or not asking about data.

Respond with ONLY one word:
analytical
or
conversational
Do not explain.
"""),
        ("human",
         f"""Previous Context:
{context}

User Query:
{query}
""")
    ])

    chain = prompt | llm | StrOutputParser()

    result = chain.invoke({}).strip().lower()

    if "analytical" in result:
        return "analytical"
    else:
        return "conversational"
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agent.sql_generator import get_llm

def classify_intent(query, context=""):

    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         """You are an intent classifier for a Business Intelligence assistant.

            Classify the user's request as exactly one of:

            analytical
            conversational

            ANALYTICAL:
            The user wants information that must be retrieved or calculated
            from the business database.

            Examples:
            - Show revenue by region
            - What is total revenue?
            - Which region had the lowest sales?
            - Show sales in 2018
            - Compare 2017 and 2018 revenue
            - Give me insights on revenue
            - What are the top 5 product categories?
            - Show monthly sales trend

            CONVERSATIONAL:
            The user is greeting, asking about the assistant,
            asking for help, explaining their task, or making a request
            that does not require querying the business database.

            Examples:
            - Hi
            - Hello
            - What can you do?
            - Can you help me?
            - Can you do my homework?
            - Can you do my homework which consists of analytics?
            - Explain this project
            - How does this work?

            IMPORTANT:
            Do NOT classify a request as analytical merely because it contains
            words such as "analytics", "data", "business", "sales", or "analysis".

            The user must actually request a business metric, comparison,
            ranking, trend, aggregation, or insight that can be obtained
            from the database.

            Return ONLY:
            analytical
            or
            conversational"""),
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
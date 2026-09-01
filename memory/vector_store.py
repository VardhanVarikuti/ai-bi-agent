from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings


# ==========================================================
# EMBEDDING MODEL
# ==========================================================

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ==========================================================
# SESSION VECTOR STORE
# ==========================================================

def create_vector_store():
    """
    Create an in-memory Chroma vector store.

    This store exists only while the application session is active.
    No conversation data is persisted to disk.
    """

    return Chroma(
        collection_name="ai_bi_memory",
        embedding_function=embedding_model
    )


# ==========================================================
# STORE INTERACTION
# ==========================================================

def store_interaction(
    vector_store,
    question,
    sql,
    summary
):
    """
    Store an interaction in the current session's vector memory.
    """

    content = f"""
User Question:
{question}

Generated SQL:
{sql}

Executive Summary:
{summary}
"""

    document = Document(
        page_content=content,
        metadata={
            "type": "interaction"
        }
    )

    vector_store.add_documents(
        [document]
    )


# ==========================================================
# RETRIEVE CONTEXT
# ==========================================================

def retrieve_context(
    vector_store,
    query,
    k=3
):
    """
    Retrieve semantically relevant interactions
    from the current session only.
    """

    if vector_store is None:
        return ""

    results = vector_store.similarity_search(
        query,
        k=k
    )

    if not results:
        return ""

    return "\n\n".join(
        result.page_content
        for result in results
    )
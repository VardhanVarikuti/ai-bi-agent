from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# Use local embeddings (free)
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vector_store = Chroma(
    collection_name="ai_bi_memory",
    embedding_function=embedding_model,
    persist_directory="./chroma_memory"
)

def store_interaction(question, sql, summary):
    content = f"""
    User Question: {question}
    SQL: {sql}
    Summary: {summary}
    """
    doc = Document(page_content=content)
    vector_store.add_documents([doc])
    # vector_store.persist()

def retrieve_context(query, k=3):
    results = vector_store.similarity_search(query, k=k)
    return "\n\n".join([r.page_content for r in results])
import chromadb

from agent.db import get_schema


# ==========================================================
# ChromaDB Configuration
# ==========================================================

CHROMA_PATH = "chroma_schema_db"

client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

schema_collection = client.get_or_create_collection(
    name="schema_metadata"
)


# ==========================================================
# Build Table Document
# ==========================================================

def build_table_document(table_name, table_info):
    """
    Convert PostgreSQL table metadata into a semantic
    document suitable for ChromaDB retrieval.
    """

    lines = [
        f"TABLE: {table_name}",
        "",
        "COLUMNS:"
    ]

    # ------------------------------------------------------
    # Columns
    # ------------------------------------------------------

    for column in table_info["columns"]:

        nullable = (
            "nullable"
            if column["nullable"]
            else "not nullable"
        )

        lines.append(
            f"- {column['name']}: "
            f"{column['type']} ({nullable})"
        )

    # ------------------------------------------------------
    # Relationships
    # ------------------------------------------------------

    if table_info["foreign_keys"]:

        lines.append("")
        lines.append("RELATIONSHIPS:")

        for fk in table_info["foreign_keys"]:

            columns = ", ".join(
                fk["column"]
            )

            references = ", ".join(
                fk["references_column"]
            )

            lines.append(
                f"- {table_name}.{columns} "
                f"→ {fk['references_table']}.{references}"
            )

    return "\n".join(lines)


# ==========================================================
# Synchronize PostgreSQL → ChromaDB
# ==========================================================

def sync_schema():
    """
    Read the current PostgreSQL schema and synchronize
    it with the ChromaDB schema collection.

    PostgreSQL remains the source of truth.
    ChromaDB acts as the semantic schema index.
    """

    schema = get_schema()

    if not schema:
        return 0

    documents = []
    ids = []
    metadatas = []

    for table_name, table_info in schema.items():

        document = build_table_document(
            table_name,
            table_info
        )

        documents.append(document)

        ids.append(
            f"table_{table_name}"
        )

        metadatas.append({
            "type": "table",
            "table": table_name
        })

    # ------------------------------------------------------
    # Remove stale schema entries
    #
    # If a table existed previously but was removed from
    # PostgreSQL, upsert() alone would leave it in Chroma.
    # ------------------------------------------------------

    existing = schema_collection.get()

    existing_ids = existing.get(
        "ids",
        []
    )

    if existing_ids:
        schema_collection.delete(
            ids=existing_ids
        )

    # ------------------------------------------------------
    # Insert current schema
    # ------------------------------------------------------

    if documents:

        schema_collection.add(
            documents=documents,
            ids=ids,
            metadatas=metadatas
        )

    return len(documents)


# ==========================================================
# Retrieve Relevant Schema
# ==========================================================

def retrieve_schema(query, n_results=5):
    """
    Retrieve the most relevant table schemas from ChromaDB.

    Returns:
        str:
            Relevant schema context.

        "":
            If ChromaDB is empty or retrieval is not
            sufficiently useful.

    The empty string is important because app.py can then
    trigger the PostgreSQL metadata fallback.
    """

    if not query or not query.strip():
        return ""

    collection_count = schema_collection.count()

    # ------------------------------------------------------
    # ChromaDB has no indexed schema.
    #
    # Do NOT automatically retrieve the entire PostgreSQL
    # schema here.
    #
    # The caller should decide whether to synchronize or
    # use the PostgreSQL fallback.
    # ------------------------------------------------------

    if collection_count == 0:
        return ""

    # ------------------------------------------------------
    # Limit retrieval
    # ------------------------------------------------------

    n_results = max(
        1,
        min(
            n_results,
            collection_count
        )
    )

    # ------------------------------------------------------
    # Semantic search
    # ------------------------------------------------------

    results = schema_collection.query(
        query_texts=[query],
        n_results=n_results,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    documents = results.get(
        "documents",
        [[]]
    )[0]

    distances = results.get(
        "distances",
        [[]]
    )[0]

    if not documents:
        return ""

    # ------------------------------------------------------
    # Filter weak retrieval results
    #
    # Chroma distance depends on the embedding function
    # and configuration, so we use this conservatively.
    #
    # If no distances are available, we keep the results.
    # ------------------------------------------------------

    relevant_documents = []

    for index, document in enumerate(documents):

        if not document:
            continue

        if distances:

            distance = distances[index]

            # Conservative threshold.
            #
            # If the result is extremely distant, don't
            # blindly send it to the SQL-generating LLM.
            if distance > 1.5:
                continue

        relevant_documents.append(
            document
        )

    # ------------------------------------------------------
    # Retrieval failed / weak
    #
    # Return empty string so app.py can use the PostgreSQL
    # targeted fallback.
    # ------------------------------------------------------

    if not relevant_documents:
        return ""

    return "\n\n".join(
        relevant_documents
    )
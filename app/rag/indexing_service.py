
from app.rag.document_loader import load_policy_document
from app.rag.chunker import chunk_document
from app.rag.embedding_service import generate_embedding
from app.rag.vector_store import store_chunks


def index_policy_document():
    """
    Load the HR policy, create chunks,
    generate embeddings and store them in ChromaDB.
    """

    document = load_policy_document()
    chunks = chunk_document(document)

    indexed_chunks = []

    for chunk in chunks:
        embedding = generate_embedding(chunk["text"])

        indexed_chunks.append({
            **chunk,
            "embedding": embedding
        })

    stored_count = store_chunks(indexed_chunks)

    print(f"Successfully stored {stored_count} chunks in ChromaDB")

    return indexed_chunks

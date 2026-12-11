
import chromadb
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "knowledge-base" / "chroma_db"

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="hr_policy",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(chunks):
    """
    Store policy chunks and their embeddings in ChromaDB.
    """

    if not chunks:
        raise ValueError("No chunks provided for storage")

    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        embeddings=[chunk["embedding"] for chunk in chunks],
        metadatas=[
            {"section": chunk["section"]}
            for chunk in chunks
        ]
    )

    return collection.count()

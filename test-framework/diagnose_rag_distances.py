import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.embedding_service import generate_embedding
from app.rag.vector_store import collection


questions = [
    "How many days can I take when I am unwell?",
    "How many annual holidays do employees receive?",
    "Can unused annual leave be transferred to next year?",
    "How many casual leave days are available?",
    "Who is responsible for approving leave?"
]


for question in questions:

    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    question_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=5,
        include=["metadatas", "distances"]
    )

    for i in range(len(results["ids"][0])):

        section = results["metadatas"][0][i]["section"]
        distance = results["distances"][0][i]

        print(f"{section} | Distance: {distance:.4f}")

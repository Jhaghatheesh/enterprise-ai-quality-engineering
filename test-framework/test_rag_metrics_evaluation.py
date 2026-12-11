
import pytest

from app.rag.retrieval_service import retrieve_relevant_chunks
from app.rag.query_decomposer import decompose_query
from app.rag.embedding_service import generate_embedding
from app.rag.vector_store import collection

from utils.retrieval_metrics import (
    precision_at_k,
    recall_at_k,
    precision_at_returned
)


# Number of chunks to retrieve from ChromaDB
K = 1


# Ground-truth evaluation dataset
RAG_EVALUATION_CASES = [
    {
        "question": "How many days can I take when I am unwell?",
        "relevant_sections": ["2. Sick Leave"]
    },
    {
        "question": "How many annual holidays do employees receive?",
        "relevant_sections": ["1. Annual Leave"]
    },
    {
        "question": "Can unused annual leave be transferred to next year?",
        "relevant_sections": ["4. Leave Carry Forward"]
    },
    {
        "question": "How many casual leave days are available?",
        "relevant_sections": ["3. Casual Leave"]
    },
    {
        "question": "Who is responsible for approving leave?",
        "relevant_sections": ["5. Leave Approval"]
    }
]


@pytest.mark.parametrize(
    "test_case",
    RAG_EVALUATION_CASES
)
def test_rag_retrieval_precision_and_recall(test_case):

    # Step 1: Get the evaluation question and expected sections
    question = test_case["question"]
    relevant_sections = test_case["relevant_sections"]

    # Step 2: Retrieve actual chunks from ChromaDB
    retrieved_chunks = retrieve_relevant_chunks(
        question=question,
        top_k=K
    )

    # Step 3: Extract section names
    retrieved_sections = [
        chunk["metadata"]["section"]
        for chunk in retrieved_chunks
    ]

    # Step 4: Calculate Precision@K
    precision = precision_at_k(
        retrieved_sections,
        relevant_sections,
        K
    )

    # Step 5: Calculate precision using actual returned chunks
    returned_precision = precision_at_returned(
        retrieved_sections,
        relevant_sections,
        K
    )

    # Step 6: Calculate Recall@K
    recall = recall_at_k(
        retrieved_sections,
        relevant_sections,
        K
    )

    # Step 7: Print evaluation report
    print("\n" + "=" * 60)
    print("RAG RETRIEVAL EVALUATION REPORT")
    print("=" * 60)

    print("Question:", question)
    print("Expected sections:", relevant_sections)
    print("Retrieved sections:", retrieved_sections)

    print(f"Precision@{K}: {precision:.2%}")
    print(f"Precision@Returned: {returned_precision:.2%}")
    print(f"Recall@{K}: {recall:.2%}")

    print("=" * 60)

    # Step 8: Verify relevant section retrieval
    assert recall > 0, (
        f"Relevant policy section was not retrieved for: {question}"
    )


def test_rag_retrieval_for_multi_section_question():

    question = (
        "How many annual leave days are provided, "
        "how many can be carried forward, "
        "and who approves leave?"
    )

    relevant_sections = [
        "1. Annual Leave",
        "4. Leave Carry Forward",
        "5. Leave Approval"
    ]

    # Step 1: Decompose the original question
    sub_queries = decompose_query(question)

    print("\n" + "=" * 60)
    print("SUB-QUERY RETRIEVAL DIAGNOSTICS")
    print("=" * 60)

    # Step 2: Diagnose retrieval for each sub-query independently
    for sub_query in sub_queries:

        embedding = generate_embedding(sub_query)

        results = collection.query(
        query_embeddings=[embedding],
        n_results=1
    )

        print(f"\nSub-query: {sub_query}")

        for i, document in enumerate(results["documents"][0]):

            section = results["metadatas"][0][i]["section"]
            distance = results["distances"][0][i]

            print(f"{section} | Distance: {distance:.4f}")

    # Step 3: Retrieve using the complete question
    retrieved_chunks = retrieve_relevant_chunks(
        question=question,
        top_k=1
    )

    retrieved_sections = [
        chunk["metadata"]["section"]
        for chunk in retrieved_chunks
    ]

    # Step 4: Calculate precision
    precision = precision_at_returned(
        retrieved_sections,
        relevant_sections,
        len(retrieved_sections) if retrieved_sections else 3
    )

    # Step 5: Calculate recall across all returned sections
    recall = recall_at_k(
        retrieved_sections,
        relevant_sections,
        len(retrieved_sections) if retrieved_sections else 3
    )

    # Step 6: Print evaluation report
    print("\n" + "=" * 60)
    print("MULTI-SECTION QUESTION EVALUATION")
    print("=" * 60)

    print("Question:", question)
    print("Expected sections:", relevant_sections)
    print("Retrieved sections:", retrieved_sections)

    print(f"Precision@Returned: {precision:.2%}")
    print(f"Recall@Returned: {recall:.2%}")

    print("=" * 60)

    # Step 7: Verify all expected sections were retrieved
    assert recall == 1.0, (
        f"Not all relevant sections were retrieved. "
        f"Expected: {relevant_sections}, "
        f"Retrieved: {retrieved_sections}"
    )

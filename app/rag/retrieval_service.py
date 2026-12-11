
from app.rag.embedding_service import generate_embedding
from app.rag.vector_store import collection
from app.rag.query_decomposer import decompose_query


MAX_DISTANCE = 0.60


def retrieve_relevant_chunks(question, top_k=3):
    """
    Retrieve relevant HR policy chunks.

    1. Decompose the original question.
    2. Search ChromaDB for each sub-query.
    3. Filter results using the distance threshold.
    4. Remove duplicate policy chunks.
    5. Sort results by their best distance.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    if collection.count() == 0:
        return []

    # Step 1: Decompose the original question
    sub_queries = decompose_query(question)

    # Step 2: Store unique retrieved chunks
    unique_chunks = {}

    # Step 3: Search for each sub-query
    for sub_query in sub_queries:

        question_embedding = generate_embedding(sub_query)

        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=min(top_k, collection.count())
        )

        # Step 4: Process the retrieved chunks
        for i, document in enumerate(results["documents"][0]):

            distance = results["distances"][0][i]
            metadata = results["metadatas"][0][i]

            if distance > MAX_DISTANCE:
                continue

            # Use policy section as the unique identifier
            chunk_id = metadata["section"]

            chunk = {
                "text": document,
                "metadata": metadata,
                "distance": distance
            }

            # Step 5: Keep the best matching result
            if (
                chunk_id not in unique_chunks
                or distance < unique_chunks[chunk_id]["distance"]
            ):
                unique_chunks[chunk_id] = chunk

    # Step 6: Sort by best semantic distance
    retrieved_chunks = sorted(
        unique_chunks.values(),
        key=lambda chunk: chunk["distance"]
    )

    return retrieved_chunks

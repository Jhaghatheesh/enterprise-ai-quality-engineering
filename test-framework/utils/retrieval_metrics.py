
def precision_at_k(retrieved_sections, relevant_sections, k):
    """
    Calculate Precision@K.

    Measures the proportion of relevant sections
    among the top K retrieved sections.
    """

    if k <= 0:
        raise ValueError("k must be greater than 0")

    retrieved = retrieved_sections[:k]
    relevant = set(relevant_sections)

    relevant_retrieved = sum(
        1 for section in retrieved
        if section in relevant
    )

    return relevant_retrieved / k


def recall_at_k(retrieved_sections, relevant_sections, k):
    """
    Calculate Recall@K.

    Measures the proportion of all relevant sections
    retrieved within the top K results.
    """

    if k <= 0:
        raise ValueError("k must be greater than 0")

    relevant = set(relevant_sections)

    if not relevant:
        raise ValueError("Relevant sections cannot be empty")

    retrieved = retrieved_sections[:k]

    relevant_retrieved = sum(
        1 for section in retrieved
        if section in relevant
    )

    return relevant_retrieved / len(relevant)


def precision_at_returned(retrieved_sections, relevant_sections, k):
    """
    Calculate precision using the number of chunks actually returned.
    """

    if k <= 0:
        raise ValueError("k must be greater than 0")

    retrieved = retrieved_sections[:k]

    if not retrieved:
        return 0.0

    relevant = set(relevant_sections)

    relevant_retrieved = sum(
        1 for section in retrieved
        if section in relevant
    )

    return relevant_retrieved / len(retrieved)

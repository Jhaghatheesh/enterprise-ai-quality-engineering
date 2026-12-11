
import re


def decompose_query(question):
    """
    Split a multi-part question into smaller independent queries.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    # Split at commas or the word 'and'
    parts = re.split(
        r",\s*|\band\b",
        question,
        flags=re.IGNORECASE
    )

    # Clean each resulting query
    sub_queries = [
        part.strip(" .?!")
        for part in parts
        if part.strip(" .?!")
    ]

    # Return the original question if no meaningful split occurred
    if len(sub_queries) < 2:
        return [question.strip()]

    return sub_queries

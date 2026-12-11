
import pytest

from app.rag.retrieval_service import retrieve_relevant_chunks


# Positive tests: verify that relevant policy sections are retrieved.
@pytest.mark.parametrize(
    "question, expected_section",
    [
        (
            "How many days can I take when I am unwell?",
            "2. Sick Leave"
        ),
        (
            "How many annual holidays do employees receive?",
            "1. Annual Leave"
        ),
        (
            "Can unused annual leave be transferred to next year?",
            "4. Leave Carry Forward"
        ),
        (
            "How many casual leave days are available?",
            "3. Casual Leave"
        ),
        (
            "Who is responsible for approving leave?",
            "5. Leave Approval"
        )
    ]
)
def test_retrieval_returns_expected_section(question, expected_section):
    results = retrieve_relevant_chunks(question, top_k=3)

    retrieved_sections = [
        result["metadata"]["section"]
        for result in results
    ]

    assert expected_section in retrieved_sections, (
        f"Expected section '{expected_section}' "
        f"not found. Retrieved: {retrieved_sections}"
    )


# Negative tests: verify that unsupported questions are rejected.
@pytest.mark.parametrize(
    "question",
    [
        "What is my monthly salary?",
        "What is the company promotion policy?",
        "When will I receive my performance bonus?"
    ]
)
def test_retrieval_rejects_unsupported_questions(question):
    results = retrieve_relevant_chunks(question)

    assert results == [], (
        f"Expected no relevant chunks for '{question}', "
        f"but retrieved: {results}"
    )


# Empty question validation.
@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
        None
    ]
)
def test_retrieval_rejects_empty_question(question):
    with pytest.raises(ValueError, match="Question cannot be empty"):
        retrieve_relevant_chunks(question)


# Invalid top_k validation.
@pytest.mark.parametrize(
    "top_k",
    [
        0,
        -1
    ]
)
def test_retrieval_rejects_invalid_top_k(top_k):
    with pytest.raises(ValueError, match="top_k must be at least 1"):
        retrieve_relevant_chunks(
            question="How many sick leave days are available?",
            top_k=top_k
        )

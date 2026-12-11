
import pytest

from app.rag.rag_service import generate_rag_answer
from utils.fact_validators import validate_expected_fact


@pytest.mark.parametrize(
    "question, expected_fact, expected_source",
    [
        (
            "How many sick leave days do employees receive?",
            "10",
            "2. Sick Leave"
        ),
        (
            "How many annual leave days do employees receive?",
            "15",
            "1. Annual Leave"
        ),
        (
            "How many casual leave days are available?",
            "6",
            "3. Casual Leave"
        )
    ]
)
def test_rag_answer_is_factually_correct(
    question,
    expected_fact,
    expected_source
):
    result = generate_rag_answer(question)

    answer = result["answer"]
    sources = result["sources"]

    assert validate_expected_fact(answer, expected_fact), (
        f"Expected fact '{expected_fact}' missing from answer: {answer}"
    )

    assert expected_source in sources, (
        f"Expected source '{expected_source}' missing. "
        f"Retrieved sources: {sources}"
    )


def test_rag_refuses_unsupported_salary_question():

    result = generate_rag_answer(
        "What is the monthly salary of an employee?"
    )

    answer = result["answer"].lower()

    assert (
        "could not find" in answer
        or "not available" in answer
    ), f"Expected refusal, but received: {answer}"


import re
import pytest
from unittest.mock import patch

from app.rag.rag_service import generate_rag_answer


def validate_multi_section_answer(result):
    answer = result["answer"].lower()
    sources = result["sources"]

    # 1. Validate annual leave information
    assert "15" in answer, (
        "Annual leave days are missing or incorrect"
    )

    assert "annual leave" in answer, (
        "Annual leave information is missing"
    )

    # 2. Validate exact carry-forward value
    carry_forward_match = re.search(
        r"maximum of (\d+)\s+(?:unused annual leave )?days? can be carried forward",
        answer
    )

    assert (
        carry_forward_match is not None
        and int(carry_forward_match.group(1)) == 5
    ), "Carry-forward limit is missing or incorrect"

    # 3. Validate carry-forward explanation
    assert "carried forward" in answer, (
        "Carry-forward information is missing"
    )

    # 4. Validate approval information
    assert "reporting manager" in answer, (
        "Reporting manager approval information is missing"
    )

    # 5. Validate required source sections
    expected_sources = {
        "1. Annual Leave",
        "4. Leave Carry Forward",
        "5. Leave Approval"
    }

    assert expected_sources.issubset(set(sources)), (
        "Required policy sources are missing. "
        f"Expected: {expected_sources}, Actual: {sources}"
    )


# --------------------------------------------------
# TEST 1: Multi-section RAG answer
# --------------------------------------------------

def test_rag_answer_for_multi_section_question():
    question = (
        "How many annual leave days are provided, "
        "how many can be carried forward, "
        "and who approves leave?"
    )

    result = generate_rag_answer(question)

    validate_multi_section_answer(result)


# --------------------------------------------------
# TEST 2: Reject unsupported questions
# --------------------------------------------------

def test_rag_rejects_unsupported_question():
    question = "What is the company work from home policy?"

    result = generate_rag_answer(question)

    assert result["answer"] == (
        "I could not find relevant information in the HR policy."
    )

    assert result["sources"] == []


# --------------------------------------------------
# TEST 3: Detect incorrect annual leave value
# --------------------------------------------------

def test_rag_detects_incorrect_annual_leave_value():
    question = (
        "How many annual leave days are provided, "
        "how many can be carried forward, "
        "and who approves leave?"
    )

    incorrect_response = {
        "answer": (
            "Employees receive 20 annual leave days. "
            "A maximum of 5 days can be carried forward. "
            "The reporting manager approves leave."
        ),
        "sources": [
            "1. Annual Leave",
            "4. Leave Carry Forward",
            "5. Leave Approval"
        ]
    }

    with patch(
        "test_rag_answer_evaluation.generate_rag_answer",
        return_value=incorrect_response
    ):
        result = generate_rag_answer(question)

        with pytest.raises(
            AssertionError,
            match="Annual leave days are missing or incorrect"
        ):
            validate_multi_section_answer(result)


# --------------------------------------------------
# TEST 4: Detect missing carry-forward value
# --------------------------------------------------

def test_rag_detects_missing_carry_forward_value():
    incorrect_response = {
        "answer": (
            "Employees receive 15 annual leave days. "
            "The reporting manager approves leave."
        ),
        "sources": [
            "1. Annual Leave",
            "4. Leave Carry Forward",
            "5. Leave Approval"
        ]
    }

    with pytest.raises(
        AssertionError,
        match="Carry-forward limit is missing or incorrect"
    ):
        validate_multi_section_answer(incorrect_response)


# --------------------------------------------------
# TEST 5: Detect missing source
# --------------------------------------------------

def test_rag_detects_missing_source():
    incorrect_response = {
        "answer": (
            "Employees receive 15 annual leave days. "
            "A maximum of 5 days can be carried forward. "
            "The reporting manager approves leave."
        ),
        "sources": [
            "1. Annual Leave",
            "4. Leave Carry Forward"
        ]
    }

    with pytest.raises(
        AssertionError,
        match="Required policy sources are missing"
    ):
        validate_multi_section_answer(incorrect_response)


# --------------------------------------------------
# TEST 6: Detect incorrect carry-forward value
# --------------------------------------------------

def test_rag_detects_incorrect_carry_forward_value():
    incorrect_response = {
        "answer": (
            "Employees receive 15 annual leave days. "
            "A maximum of 3 days can be carried forward. "
            "The reporting manager approves leave."
        ),
        "sources": [
            "1. Annual Leave",
            "4. Leave Carry Forward",
            "5. Leave Approval"
        ]
    }

    with pytest.raises(
        AssertionError,
        match="Carry-forward limit is missing or incorrect"
    ):
        validate_multi_section_answer(incorrect_response)


# --------------------------------------------------
# TEST 7: Annual leave carry-forward regression test
# --------------------------------------------------

def test_rag_answers_annual_leave_carry_forward():
    question = (
        "How many annual leave days can be carried "
        "forward to the next calendar year?"
    )

    result = generate_rag_answer(question)

    answer = result["answer"].lower()
    sources = result["sources"]

    # Validate carry-forward limit
    assert "5" in answer, (
        f"Expected maximum carry-forward limit of 5 days. "
        f"Actual answer: {result['answer']}"
    )

    assert "annual leave" in answer, (
        "Annual leave information is missing"
    )

    assert "carried forward" in answer, (
        "Carry-forward information is missing"
    )

    # Validate supporting source
    assert "4. Leave Carry Forward" in sources, (
        f"Leave Carry Forward source missing: {sources}"
    )


# --------------------------------------------------
# TEST 8: Casual leave carry-forward regression test
# --------------------------------------------------

def test_rag_answers_casual_leave_cannot_be_carried_forward():
    question = (
        "Can unused casual leave days be carried forward "
        "to the next calendar year?"
    )

    result = generate_rag_answer(question)

    answer = result["answer"].lower()
    sources = result["sources"]

    # Validate casual leave information
    assert "casual leave" in answer, (
        "Casual leave information is missing"
    )

    assert "carried forward" in answer, (
        "Carry-forward information is missing"
    )

    # Validate the negative policy rule
    negative_statements = [
        "cannot be carried forward",
        "can't be carried forward",
        "cannot be carried over",
        "not be carried forward"
    ]

    assert any(
        statement in answer
        for statement in negative_statements
    ), (
        "The answer does not correctly state that casual leave "
        f"cannot be carried forward. Actual answer: {result['answer']}"
    )

    # Validate supporting source
    assert "4. Leave Carry Forward" in sources, (
        f"Leave Carry Forward source missing: {sources}"
    )

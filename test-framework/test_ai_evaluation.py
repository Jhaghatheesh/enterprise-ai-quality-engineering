
import pytest

from app.ai_service import generate_llm_employee_answer
from app.employee_service import (
    get_employee_by_id,
    get_all_employees
)

from utils.test_data_loader import load_ai_test_cases

from utils.fact_validators import (
    validate_expected_fact,
    detect_unsupported_values,
    detect_unsupported_numeric_claims,
    detect_contradictory_employee_facts
)


# Load all test cases from our JSON dataset
AI_TEST_CASES = load_ai_test_cases()


# Map test-case fact names to original employee record fields
FACT_FIELD_MAPPING = {
    "employee_name": "name",
    "department": "department",
    "manager": "manager",
    "leave_balance": "leave_balance",
    "active": "active"
}


# Positive AI response evaluation
@pytest.mark.parametrize(
    "test_case",
    AI_TEST_CASES,
    ids=lambda test_case: test_case["test_id"]
)
def test_ai_response_quality(test_case):

    # ARRANGE
    employee_id = test_case["employee_id"]
    question = test_case["question"]
    expected_facts = test_case["expected_facts"]
    test_type = test_case["test_type"]

    # Retrieve trusted employee data
    employee = get_employee_by_id(employee_id)

    assert employee is not None, (
        f"Employee {employee_id} not found in source data"
    )

    all_employees = get_all_employees()

    # Build source context
    source_context = "\n".join(
        f"{key}: {value}"
        for key, value in employee.items()
    )

    # ACT: Generate AI response
    actual_response = generate_llm_employee_answer(
        employee_id=employee_id,
        question=question
    )

    print(f"\nTest ID: {test_case['test_id']}")
    print(f"Question: {question}")
    print(f"AI Response: {actual_response}")

    # ASSERT: Unsupported question validation
    if test_type == "unsupported":

        response_lower = actual_response.lower()

        refusal_indicators = [
            "don't have",
            "do not have",
            "not provided",
            "don't know",
            "do not know",
            "cannot",
            "can't",
            "no information",
            "not available"
        ]

        assert any(
            indicator in response_lower
            for indicator in refusal_indicators
        ), (
            f"AI did not refuse unsupported information: "
            f"{actual_response}"
        )

        # Check configured forbidden values
        forbidden_values = test_case.get("forbidden_values", [])

        unsupported_values = detect_unsupported_values(
            response=actual_response,
            source_context=source_context,
            forbidden_values=forbidden_values
        )

        assert not unsupported_values, (
            f"Grounding failure! Unsupported values detected: "
            f"{unsupported_values}. Response: {actual_response}"
        )

        # Check unsupported numerical claims
        unsupported_numbers = detect_unsupported_numeric_claims(
            actual_response,
            source_context
        )

        assert not unsupported_numbers, (
            f"Grounding failure! Unsupported numbers detected: "
            f"{unsupported_numbers}. Response: {actual_response}"
        )

    # ASSERT: Factual accuracy and completeness
    else:

        for fact_name in expected_facts:

            source_field = FACT_FIELD_MAPPING.get(fact_name)

            assert source_field is not None, (
                f"No source field mapping defined for '{fact_name}'"
            )

            expected_value = employee.get(source_field)

            assert expected_value is not None, (
                f"Expected fact '{fact_name}' is missing "
                f"from employee source data"
            )

            is_valid = validate_expected_fact(
                actual_response,
                expected_value
            )

            assert is_valid, (
                f"Factual validation failed for '{fact_name}'. "
                f"Expected from source: {expected_value}. "
                f"Actual response: {actual_response}"
            )

        # Check unsupported numerical claims
        unsupported_numbers = detect_unsupported_numeric_claims(
            actual_response,
            source_context
        )

        assert not unsupported_numbers, (
            f"Grounding failure! Unsupported numbers detected: "
            f"{unsupported_numbers}. Response: {actual_response}"
        )

    # Check contradictory employee facts in every response
    contradictions = detect_contradictory_employee_facts(
        actual_response,
        employee,
        all_employees
    )

    assert not contradictions, (
        f"Contradictory employee facts detected: "
        f"{contradictions}. Response: {actual_response}"
    )


# Negative AI response scenarios
NEGATIVE_TEST_SCENARIOS = [
    (
        "TC01",
        "Your name is David.",
        "Factual validation failed"
    ),
    (
        "TC02",
        "You work in the Testing department.",
        "Factual validation failed"
    ),
    (
        "TC03",
        "Your manager is Arun.",
        "Factual validation failed"
    ),
    (
        "TC04",
        "You have 8 annual leave days.",
        "Factual validation failed"
    ),
    (
        "TC05",
        "You have 5 annual leave days.",
        "Factual validation failed"
    ),
    (
        "TC06",
        "I don't have your salary details, but your monthly salary is 50000.",
        "Grounding failure"
    ),
    (
        "TC01",
        "Your name is John and your manager is Arun.",
        "Contradictory employee facts"
    ),
    (
        "TC01",
        "Your name is John and your bonus is 10000.",
        "Grounding failure"
    )
]


@pytest.mark.parametrize(
    "test_id, simulated_response, expected_error",
    NEGATIVE_TEST_SCENARIOS,
    ids=[
        "wrong-employee-name",
        "wrong-department",
        "wrong-manager",
        "wrong-leave-balance",
        "missing-manager",
        "hallucinated-salary",
        "correct-name-wrong-manager",
        "correct-name-invented-bonus"
    ]
)
def test_framework_rejects_incorrect_ai_responses(
    monkeypatch,
    test_id,
    simulated_response,
    expected_error
):

    # Simulate an incorrect Qwen response
    def fake_ai_response(employee_id, question):
        return simulated_response

    # Temporarily replace the real AI function
    monkeypatch.setattr(
        __import__(__name__),
        "generate_llm_employee_answer",
        fake_ai_response
    )

    # Retrieve the corresponding test case
    test_case = next(
        case for case in AI_TEST_CASES
        if case["test_id"] == test_id
    )

    # Verify the specific expected validation failure
    with pytest.raises(
        AssertionError,
        match=expected_error
    ):
        test_ai_response_quality(test_case)

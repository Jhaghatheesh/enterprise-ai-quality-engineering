
from utils.validators import validate_ai_response_contains_facts

from utils.validators import evaluate_ai_response
from app.ai_service import generate_employee_answer
# Test 1: Correct AI response
def test_correct_ai_response():

    response = "Francis has 8 annual leave days."

    expected_terms = ["Francis", "8", "annual leave"]

    validate_ai_response_contains_facts(
        response,
        expected_terms
    )


# Test 2: Incorrect AI response
def test_incorrect_ai_response():

    response = "Francis has 15 annual leave days."

    expected_terms = ["Francis", "8", "annual leave"]

    try:
        validate_ai_response_contains_facts(
            response,
            expected_terms
        )
    except AssertionError:
        pass
    else:
        raise AssertionError(
            "Validator failed to identify incorrect AI response"
        )


# Test 3: Empty AI response
def test_empty_ai_response():

    response = ""

    try:
        validate_ai_response_contains_facts(
            response,
            ["Francis"]
        )
    except AssertionError:
        pass
    else:
        raise AssertionError(
            "Validator failed to identify empty response"
        )

# Test 4: Correct AI response
def test_ai_response_quality_passed():

    response = "Francis has 8 annual leave days."

    result = evaluate_ai_response(
        response,
        ["Francis", "8", "annual leave"],
        ["Francis has 12 annual leave days"]
    )

    assert result["passed"] is True
    assert result["issues"] == []


# Test 5: AI response with missing facts
def test_ai_response_missing_facts():

    response = "Francis has 8 days."

    result = evaluate_ai_response(
        response,
        ["Francis", "8", "annual leave"]
    )

    assert result["passed"] is False
    assert len(result["issues"]) > 0


# Test 6: AI response with prohibited claim
def test_ai_response_prohibited_claim():

    response = "Francis has 12 annual leave days."

    result = evaluate_ai_response(
        response,
        ["Francis", "annual leave"],
        ["Francis has 12 annual leave days"]
    )

    assert result["passed"] is False


# Test 7: Empty AI response
def test_ai_response_empty():

    response = ""

    result = evaluate_ai_response(
        response,
        ["Francis", "8", "annual leave"]
    )

    assert result["passed"] is False
    assert "AI response is empty" in result["issues"]


# Test 8: Generate answer for active employee
def test_generate_active_employee_answer():

    response = generate_employee_answer(101)

    assert "Francis" in response
    assert "8" in response
    assert "QA" in response


# Test 9: Generate answer for inactive employee
def test_generate_inactive_employee_answer():

    response = generate_employee_answer(104)

    assert "inactive employee" in response


# Test 10: Generate answer for invalid employee
def test_generate_invalid_employee_answer():

    response = generate_employee_answer(999)

    assert "could not find" in response

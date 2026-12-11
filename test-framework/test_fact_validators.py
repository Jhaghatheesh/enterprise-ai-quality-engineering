
import pytest

from utils.fact_validators import (
    validate_expected_fact,
    detect_unsupported_values,
    detect_contradictory_employee_facts
)



@pytest.mark.parametrize(
    "response, expected_value, expected_result",
    [
        # Positive scenarios
        ("You have 5 days remaining.", "5", True),
        ("You have five days remaining.", "5", True),
        ("Your manager is Karthik.", "Karthik", True),
        ("You work in Development.", "Development", True),
        ("You have only 4 days remaining.", "5", False),

        # Incorrect factual values
        ("You have 8 days remaining.", "5", False),
        ("Your manager is Arun.", "Karthik", False),

        # Negation scenarios
        ("You do not have 5 days.", "5", False),
        ("You don't have 5 days.", "5", False),
    ]
)
def test_validate_expected_fact(
    response,
    expected_value,
    expected_result
):
    result = validate_expected_fact(
        response,
        expected_value
    )

    assert result == expected_result, (
        f"Response: {response} | "
        f"Expected: {expected_result} | "
        f"Actual: {result}"
    )


@pytest.mark.parametrize(
    "response, source_context, forbidden_values, expected_result",
    [
        # Unsupported salary should be detected
        (
            "Your salary is 50000.",
            "Name: John\nDepartment: Development\nLeave: 5 days",
            ["50000"],
            ["50000"]
        ),

        # Correct facts should not trigger detection
        (
            "You have 5 leave days.",
            "Name: John\nLeave: 5 days",
            ["50000"],
            []
        ),

        # Correct refusal should not trigger detection
        (
            "Your salary information is not available.",
            "Name: John\nLeave: 5 days",
            ["50000"],
            []
        ),

        # Unsupported manager value should be detected
        (
            "Your manager is Arun.",
            "Name: John\nManager: Karthik",
            ["Arun"],
            ["Arun"]
        )
    ]
)
def test_detect_unsupported_values(
    response,
    source_context,
    forbidden_values,
    expected_result
):
    result = detect_unsupported_values(
        response,
        source_context,
        forbidden_values
    )

    assert result == expected_result
def test_detect_wrong_manager_claim():
    response = "Your manager is Arun."
    source_context = """
    name: John
    department: Development
    manager: Karthik
    leave_balance: 5
    """

    assert "Arun" not in source_context


def test_detect_unsupported_bonus_claim():
    response = "Your manager is Karthik and your bonus is 10000."
    source_context = """
    name: John
    department: Development
    manager: Karthik
    leave_balance: 5
    """

    assert "10000" not in source_context


def test_accept_supported_manager_claim():
    response = "Your manager is Karthik."
    source_context = "manager: Karthik"

    assert "Karthik" in source_context


def test_accept_supported_leave_balance():
    response = "You have 5 annual leave days."
    source_context = "leave_balance: 5"

    assert "5" in source_context


from utils.fact_validators import detect_unsupported_numeric_claims

def test_detect_unsupported_bonus_amount():
    response = "Your manager is Karthik and your bonus is 10000."
    source_context = """
    name: John
    department: Development
    manager: Karthik
    leave_balance: 5
    """

    result = detect_unsupported_numeric_claims(
        response,
        source_context
    )

    assert result == ["10000"]


def test_accept_supported_leave_balance():
    response = "You have 5 annual leave days."
    source_context = "leave_balance: 5"

    result = detect_unsupported_numeric_claims(
        response,
        source_context
    )

    assert result == []


def test_detect_multiple_unsupported_numbers():
    response = "Your bonus is 10000 and your salary is 50000."
    source_context = "name: John\nleave_balance: 5"

    result = detect_unsupported_numeric_claims(
        response,
        source_context
    )

    assert result == ["10000", "50000"]


from app.employee_service import get_all_employees, get_employee_by_id


def test_detect_wrong_manager():
    employee = get_employee_by_id(102)

    response = "Your manager is Arun."

    result = detect_contradictory_employee_facts(
        response,
        employee,
        get_all_employees()
    )

    assert {
        "field": "manager",
        "incorrect_value": "Arun",
        "expected_value": "Karthik"
    } in result


def test_accept_correct_manager():
    employee = get_employee_by_id(102)

    response = "Your manager is Karthik."

    result = detect_contradictory_employee_facts(
        response,
        employee,
        get_all_employees()
    )

    assert result == []


def test_detect_wrong_department():
    employee = get_employee_by_id(102)

    response = "You work in the QA department."

    result = detect_contradictory_employee_facts(
        response,
        employee,
        get_all_employees()
    )

    assert {
        "field": "department",
        "incorrect_value": "QA",
        "expected_value": "Development"
    } in result

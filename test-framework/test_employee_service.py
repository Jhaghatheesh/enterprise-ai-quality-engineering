
import pytest
import app.employee_service

@pytest.fixture
def employee_test_setup():

    print("SETUP: Preparing employee test data")

    employee_id = 101

    yield employee_id

    print("TEARDOWN: Cleaning up after employee test")


@pytest.fixture
def employee_id():
    return 101


@pytest.fixture
def inactive_employee_id():
    return 104


@pytest.fixture
def invalid_employee_id():
    return 999


# Test 1: Verify all employees are retrieved
def test_get_all_employees():

    employees = app.employee_service.get_all_employees()

    assert len(employees) == 4


# Test 2: Verify employee search
def test_get_employee_by_id(employee_id):

    employee = app.employee_service.get_employee_by_id(employee_id)

    assert employee is not None
    assert employee["name"] == "Francis"
    assert employee["department"] == "QA"


# Test 3: Verify active employee leave balance
def test_active_employee_leave_balance(employee_id):

    balance = app.employee_service.check_leave_balance(employee_id)

    assert balance == 8


# Test 4: Verify inactive employee
def test_inactive_employee(inactive_employee_id):

    balance = app.employee_service.check_leave_balance(inactive_employee_id)

    assert balance == "Inactive Employee"


# Test 5: Verify invalid employee ID
def test_invalid_employee_id(invalid_employee_id):

    balance = app.employee_service.check_leave_balance(invalid_employee_id)

    assert balance == "Employee Not Found"

    # Test 6: Verify employee search using setup and teardown

def test_employee_search_with_setup(employee_test_setup):

    employee = app.employee_service.get_employee_by_id(employee_test_setup)

    assert employee is not None

    assert employee["name"] == "Francis"

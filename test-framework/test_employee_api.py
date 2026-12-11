
import pytest

from utils.validators import (
    validate_required_fields,
    validate_data_type,
    validate_field_value
)


# Demo authentication tokens
EMPLOYEE_101 = {"Authorization": "Bearer employee-101-token"}
EMPLOYEE_102 = {"Authorization": "Bearer employee-102-token"}
MANAGER_201 = {"Authorization": "Bearer manager-201-token"}
MANAGER_202 = {"Authorization": "Bearer manager-202-token"}
HR_ADMIN = {"Authorization": "Bearer hr-admin-301-token"}


# 1. Authentication tests

def test_employee_api_without_token(api_client):

    response = api_client.get("/employees/101")

    assert response.status_code == 401


def test_employee_api_with_invalid_token(api_client):

    response = api_client.get(
        "/employees/101",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


# 2. Employee self-access and IDOR tests

def test_employee_can_access_own_record(api_client):

    response = api_client.get(
        "/employees/101",
        headers=EMPLOYEE_101
    )

    assert response.status_code == 200

    employee = response.json()["data"]

    assert employee["id"] == 101
    assert employee["name"] == "Francis"


def test_employee_cannot_access_another_employee(api_client):

    response = api_client.get(
        "/employees/102",
        headers=EMPLOYEE_101
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You are not authorized to access this employee"
    )


def test_employee_cannot_access_another_employee_ai_data(api_client):

    response = api_client.post(
        "/ai/chat",
        headers=EMPLOYEE_101,
        json={
            "employee_id": 102,
            "question": "What is the leave balance?"
        }
    )

    # Authorization must reject the request before calling the LLM.
    assert response.status_code == 403


# 3. Manager authorization tests

@pytest.mark.parametrize(
    "token, employee_id, expected_status",
    [
        ("manager-201-token", 101, 200),
        ("manager-201-token", 103, 200),
        ("manager-201-token", 102, 403),
        ("manager-201-token", 104, 403),

        ("manager-202-token", 102, 200),
        ("manager-202-token", 104, 200),
        ("manager-202-token", 101, 403),
        ("manager-202-token", 103, 403),
    ]
)
def test_manager_team_access(
    api_client,
    token,
    employee_id,
    expected_status
):

    response = api_client.get(
        f"/employees/{employee_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == expected_status


# 4. HR Admin authorization tests

@pytest.mark.parametrize("employee_id", [101, 102, 103, 104])
def test_hr_admin_can_access_all_employees(
    api_client,
    employee_id
):

    response = api_client.get(
        f"/employees/{employee_id}",
        headers=HR_ADMIN
    )

    assert response.status_code == 200
    assert response.json()["data"]["id"] == employee_id


# 5. Employee-list filtering tests

def test_employee_can_only_see_own_record(api_client):

    response = api_client.get(
        "/employees",
        headers=EMPLOYEE_101
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert response.json()["count"] == 1
    assert len(data) == 1
    assert data[0]["id"] == 101


def test_manager_can_only_see_assigned_team(api_client):

    response = api_client.get(
        "/employees",
        headers=MANAGER_201
    )

    assert response.status_code == 200

    data = response.json()["data"]

    employee_ids = {employee["id"] for employee in data}

    assert response.json()["count"] == 2
    assert employee_ids == {101, 103}


def test_hr_admin_can_see_all_employees(api_client):

    response = api_client.get(
        "/employees",
        headers=HR_ADMIN
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert response.json()["count"] == 4
    assert len(data) == 4


# 6. Leave balance authorization tests

def test_employee_can_access_own_leave_balance(api_client):

    response = api_client.get(
        "/employees/101/leave-balance",
        headers=EMPLOYEE_101
    )

    assert response.status_code == 200
    assert response.json()["leave_balance"] == 8


def test_employee_cannot_access_another_leave_balance(api_client):

    response = api_client.get(
        "/employees/102/leave-balance",
        headers=EMPLOYEE_101
    )

    assert response.status_code == 403


def test_hr_admin_can_access_inactive_employee_leave_balance(api_client):

    response = api_client.get(
        "/employees/104/leave-balance",
        headers=HR_ADMIN
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Inactive Employee"


def test_invalid_employee_leave_balance(api_client):

    response = api_client.get(
        "/employees/999/leave-balance",
        headers=HR_ADMIN
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Employee Not Found"


# 7. Employee response schema validation

def test_employee_response_schema(api_client):

    response = api_client.get(
        "/employees/101",
        headers=EMPLOYEE_101
    )

    assert response.status_code == 200

    employee = response.json()["data"]

    required_fields = [
        "id",
        "name",
        "department",
        "active",
        "leave_balance",
        "manager",
        "manager_id"
    ]

    validate_required_fields(employee, required_fields)

    validate_data_type(employee, "id", int)
    validate_data_type(employee, "name", str)
    validate_data_type(employee, "department", str)
    validate_data_type(employee, "active", bool)
    validate_data_type(employee, "leave_balance", int)
    validate_data_type(employee, "manager", str)
    validate_data_type(employee, "manager_id", int)

    validate_field_value(employee, "id", 101)
    validate_field_value(employee, "name", "Francis")
    validate_field_value(employee, "department", "QA")
    validate_field_value(employee, "manager_id", 201)

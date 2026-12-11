
from fastapi import HTTPException, status

from app.employee_service import get_employee_by_id


def authorize_employee_access(current_user, employee_id):

    employee = get_employee_by_id(employee_id)

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee Not Found"
        )

    role = current_user["role"]
    user_id = current_user["user_id"]

    # HR Admin can access all employees
    if role == "hr_admin":
        return employee

    # Employee can access only their own record
    if role == "employee":
        if user_id == employee_id:
            return employee

    # Manager can access only their assigned team
    if role == "manager":
        if employee["manager_id"] == user_id:
            return employee

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You are not authorized to access this employee"
    )

def get_accessible_employees(current_user):

    from app.employee_service import get_all_employees

    employees = get_all_employees()

    role = current_user["role"]
    user_id = current_user["user_id"]

    # HR Admin can see everyone
    if role == "hr_admin":
        return employees

    # Employee can see only their own record
    if role == "employee":
        return [
            employee
            for employee in employees
            if employee["id"] == user_id
        ]

    # Manager can see only their assigned team
    if role == "manager":
        return [
            employee
            for employee in employees
            if employee["manager_id"] == user_id
        ]

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You are not authorized to access employees"
    )

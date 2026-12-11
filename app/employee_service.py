
employees = [
    {
        "id": 101,
        "name": "Francis",
        "department": "QA",
        "active": True,
        "leave_balance": 8,
        "manager": "Arun",
        "manager_id": 201
    },
    {
        "id": 102,
        "name": "John",
        "department": "Development",
        "active": True,
        "leave_balance": 5,
        "manager": "Karthik",
        "manager_id": 202
    },
    {
        "id": 103,
        "name": "Priya",
        "department": "QA",
        "active": True,
        "leave_balance": 12,
        "manager": "Arun",
        "manager_id": 201
    },
    {
        "id": 104,
        "name": "David",
        "department": "Testing",
        "active": False,
        "leave_balance": 10,
        "manager": "Karthik",
        "manager_id": 202
    }
]


def get_all_employees():
    return employees


def get_employee_by_id(employee_id):

    for employee in employees:

        if employee["id"] == employee_id:
            return employee

    return None


def check_leave_balance(employee_id):

    employee = get_employee_by_id(employee_id)

    if employee is None:
        return "Employee Not Found"

    if not employee["active"]:
        return "Inactive Employee"

    return employee["leave_balance"]

import app.employee_service

# 1. Get all employees
print("===== ALL EMPLOYEES =====")


employees = app.employee_service.get_all_employees()

for employee in employees:
    print(employee["id"], employee["name"])


# 2. Search employee by ID
print("\n===== EMPLOYEE SEARCH =====")


employee = app.employee_service.get_employee_by_id(101)

print(employee)


# 3. Check leave balance
print("\n===== LEAVE BALANCE =====")

balance = app.employee_service.check_leave_balance(101)

print("Francis Leave Balance:", balance)


# 4. Check inactive employee

balance = app.employee_service.check_leave_balance(104)


print("David Leave Balance:", balance)


# 5. Check invalid employee ID

balance = app.employee_service.check_leave_balance(999)
print("Unknown Employee:", balance)

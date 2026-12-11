
from app.employee_service import get_employee_by_id
import httpx

def generate_employee_answer(employee_id):

    # Step 1: Retrieve employee information
    employee = get_employee_by_id(employee_id)

    # Step 2: Handle employee not found
    if employee is None:
        return "I could not find an employee with that ID."

    # Step 3: Handle inactive employee
    if not employee["active"]:
        return f"{employee['name']} is currently an inactive employee."

    # Step 4: Generate an answer using employee data
    name = employee["name"]
    leave_balance = employee["leave_balance"]
    department = employee["department"]

    response = (
        f"{name} works in the {department} department "
        f"and has {leave_balance} annual leave days remaining."
    )

    return response


def generate_llm_employee_answer(employee_id, question):

    # Step 1: Retrieve employee information
    employee = get_employee_by_id(employee_id)

    if employee is None:
        return "I could not find an employee with that ID."

    if not employee["active"]:
        return f"{employee['name']} is currently an inactive employee."

    # Step 2: Prepare employee context for the LLM
    employee_context = (
         f"Employee ID: {employee['id']}\n"
        f"Employee Name: {employee['name']}\n"
        f"Department: {employee['department']}\n"
        f"Manager: {employee['manager']}\n"
        f"Annual Leave Balance: {employee['leave_balance']} days\n"
        f"Employee Status: {'Active' if employee['active'] else 'Inactive'}"
    )

    # Step 3: Define the system instructions
    system_prompt = f"""
    You are an HR assistant.

    Answer the employee's question using only the employee
    information provided below.

    Employee information:
    {employee_context}

    Rules:
    - Use only the supplied employee information.
    - Do not invent employee details or company policies.
    - If the information is unavailable, say so.
    - Give clear and concise answers.
    """

    # Step 4: Send the question to the Qwen model through Ollama
    try:
        response = httpx.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "qwen2.5:3b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                "stream": False
            },
            timeout=60.0
        )

        response.raise_for_status()

        # Step 5: Extract the generated answer
        result = response.json()
        answer = result["message"]["content"].strip()

        if not answer:
            raise RuntimeError("The LLM returned an empty answer.")

        return answer

    except httpx.ConnectError as error:
        raise RuntimeError(
            "Could not connect to Ollama. Check whether Ollama is running."
        ) from error

    except httpx.TimeoutException as error:
        raise RuntimeError(
            "The LLM request timed out."
        ) from error

    except httpx.HTTPStatusError as error:
        raise RuntimeError(
            f"Ollama returned HTTP error {error.response.status_code}."
        ) from error

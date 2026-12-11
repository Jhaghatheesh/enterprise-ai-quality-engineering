import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.ai_service import generate_llm_employee_answer


def main():
    answer = generate_llm_employee_answer(
        employee_id=101,
        question="How many annual leave days does Francis have?"
    )

    print("\nQWEN RESPONSE:")
    print(answer)


if __name__ == "__main__":
    main()
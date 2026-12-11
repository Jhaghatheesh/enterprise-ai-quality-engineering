
import json
from pathlib import Path


# Locate the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Locate the AI test dataset
TEST_DATA_FILE = PROJECT_ROOT / "test-data" / "ai_test_cases.json"


def load_ai_test_cases():
    """Load AI evaluation test cases from the JSON file."""

    with open(TEST_DATA_FILE, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    return test_cases

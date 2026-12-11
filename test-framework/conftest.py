
import pytest
import httpx
import os
import json
from pathlib import Path



@pytest.fixture
def api_client():

    environment = os.getenv("TEST_ENV", "local")

    if environment == "local":
        base_url = "http://127.0.0.1:8000"

    elif environment == "qa":
        base_url = "https://qa.company.com"

    elif environment == "staging":
        base_url = "https://staging.company.com"

    else:
        raise ValueError(f"Unsupported environment: {environment}")

    with httpx.Client(base_url=base_url) as client:
        yield client



@pytest.fixture
def employee_test_data():

    file_path = Path(__file__).parent.parent / "test-data" / "employees.json"

    with open(file_path, "r", encoding="utf-8") as file:
        test_data = json.load(file)

    return test_data
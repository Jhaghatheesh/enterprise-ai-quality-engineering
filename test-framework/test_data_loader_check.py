
from utils.test_data_loader import load_ai_test_cases


def test_load_ai_test_cases():
    test_cases = load_ai_test_cases()

    # Verify that all six test cases are loaded
    assert len(test_cases) == 6

    # Verify that every test case has a test ID
    for test_case in test_cases:
        assert "test_id" in test_case
        assert "question" in test_case

    print(f"\nSuccessfully loaded {len(test_cases)} AI test cases")

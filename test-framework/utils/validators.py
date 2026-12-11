
def validate_required_fields(response_data, required_fields):

    for field in required_fields:
        assert field in response_data, f"Missing field: {field}"


def validate_data_type(data, field, expected_type):

    assert field in data, f"Missing field: {field}"

    actual_value = data[field]

    assert isinstance(actual_value, expected_type), (
        f"Field '{field}' has incorrect type. "
        f"Expected {expected_type.__name__}, "
        f"but got {type(actual_value).__name__}"
    )


def validate_field_value(data, field, expected_value):

    assert field in data, f"Missing field: {field}"

    assert data[field] == expected_value, (
        f"Incorrect value for '{field}'. "
        f"Expected {expected_value}, "
        f"but got {data[field]}"
    )


def validate_ai_response_contains_facts(response_text, required_terms):

    # Check that the AI response is a string
    assert isinstance(response_text, str), (
        "AI response must be a string"
    )

    # Check that the response is not empty
    assert response_text.strip(), (
        "AI response is empty"
    )

    # Convert response to lowercase for case-insensitive comparison
    normalized_response = response_text.lower()

    # Verify that all expected terms are present
    for term in required_terms:
        assert term.lower() in normalized_response, (
            f"Expected information '{term}' was missing "
            f"from AI response: {response_text}"
        )

def evaluate_ai_response(response, expected_facts, prohibited_claims=None):

    # Step 1: Check whether the response is empty
    if not isinstance(response, str) or not response.strip():
        return {
            "passed": False,
            "issues": ["AI response is empty"]
        }

    # Step 2: Convert response to lowercase
    normalized_response = response.lower()

    # Step 3: Find missing expected facts
    missing_facts = []

    for fact in expected_facts:
        if fact.lower() not in normalized_response:
            missing_facts.append(fact)

    # Step 4: Find prohibited claims
    detected_claims = []

    if prohibited_claims is not None:
        for claim in prohibited_claims:
            if claim.lower() in normalized_response:
                detected_claims.append(claim)

    # Step 5: Collect all quality issues
    issues = []

    if missing_facts:
        issues.append(f"Missing expected facts: {missing_facts}")

    if detected_claims:
        issues.append(f"Prohibited claims detected: {detected_claims}")

    # Step 6: Return evaluation result
    return {
        "passed": len(issues) == 0,
        "issues": issues
    }

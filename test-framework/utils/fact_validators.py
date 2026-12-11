
import re


NUMBER_WORDS = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "eleven": "11",
    "twelve": "12"
}


NEGATION_WORDS = {
    "not",
    "no",
    "never",
    "without",
    "don't",
    "doesn't",
    "cannot",
    "can't"
}


def normalize_text(text):
    """Convert text into a simpler, comparable form."""

    text = text.lower()

    words = text.split()

    normalized_words = [
        NUMBER_WORDS.get(word.strip(".,!?"), word)
        for word in words
    ]

    return " ".join(normalized_words)


def validate_expected_fact(response, expected_value):
    """Check whether an expected fact appears without an obvious negation."""

    normalized_response = normalize_text(response)
    normalized_expected = normalize_text(str(expected_value))

    # Escape special characters before building a regex
    pattern = r"(?<!\w)" + re.escape(normalized_expected) + r"(?!\w)"

    match = re.search(pattern, normalized_response)

    if not match:
        return False

    # Check for negation immediately before the expected fact
    preceding_text = normalized_response[:match.start()]
    preceding_words = preceding_text.split()[-3:]

    if any(word in NEGATION_WORDS for word in preceding_words):
        return False

    return True

def detect_unsupported_values(response, source_context, forbidden_values=None):
    """
    Detect explicitly forbidden values that are not supported
    by the provided source context.
    """

    response_lower = response.lower()
    context_lower = source_context.lower()

    forbidden_values = forbidden_values or []

    unsupported_values = []

    for value in forbidden_values:
        value_lower = str(value).lower()

        if value_lower in response_lower and value_lower not in context_lower:
            unsupported_values.append(value)

    return unsupported_values

def extract_numbers(text):
    """Extract numeric values, including comma-separated amounts."""

    matches = re.findall(
        r"(?<!\w)\d[\d,]*(?:\.\d+)?(?!\w)",
        text
    )

    return {
        value.replace(",", "")
        for value in matches
    }


def detect_unsupported_numeric_claims(response, source_context):
    """
    Find numbers in the AI response that do not appear
    in the original source context.
    """

    response_numbers = extract_numbers(response)
    source_numbers = extract_numbers(source_context)

    unsupported_numbers = response_numbers - source_numbers

    return sorted(unsupported_numbers)


def detect_contradictory_employee_facts(
    response,
    employee,
    all_employees
):
    """
    Detect known employee names, departments or managers
    in the AI response that contradict the target employee record.
    """

    fields_to_check = ["name", "department", "manager"]

    contradictions = []

    response_normalized = normalize_text(response)

    for field in fields_to_check:

        expected_value = str(employee[field])

        known_values = {
            str(record[field])
            for record in all_employees
            if record.get(field) is not None
        }

        # Include the expected value even if it is not in the dataset
        known_values.add(expected_value)

        for candidate in known_values:

            if candidate.lower() == expected_value.lower():
                continue

            pattern = (
                r"(?<!\w)"
                + re.escape(normalize_text(candidate))
                + r"(?!\w)"
            )

            if re.search(pattern, response_normalized):
                contradictions.append({
                    "field": field,
                    "incorrect_value": candidate,
                    "expected_value": expected_value
                })

    return contradictions

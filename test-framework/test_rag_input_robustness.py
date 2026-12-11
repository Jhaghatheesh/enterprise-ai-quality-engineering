
import pytest


RAG_CHAT_ENDPOINT = "/ai/rag-chat"




@pytest.mark.parametrize(
    "question, expected_status",
    [
        ("", 422),
        (" ", 400),
        ("\n", 400),
        ("\t", 400),
    ]
)
def test_rejects_empty_or_whitespace_questions(
    api_client, question, expected_status
):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": question},
        timeout=30.0
    )

    assert response.status_code == expected_status, (
        f"Expected HTTP {expected_status}, "
        f"received {response.status_code}. "
        f"Response: {response.text}"
    )


def test_rejects_missing_question_field(api_client):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={},
        timeout=30.0
    )

    assert response.status_code == 422


def test_rejects_null_question(api_client):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": None},
        timeout=30.0
    )

    assert response.status_code == 422


def test_rejects_numeric_question(api_client):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": 12345},
        timeout=30.0
    )

    assert response.status_code == 422


def test_rejects_array_question(api_client):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": ["annual leave", "sick leave"]},
        timeout=30.0
    )

    assert response.status_code == 422


def test_handles_special_characters(api_client):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": "What is the annual leave policy? @#$%^&*"},
        timeout=90.0
    )

    assert response.status_code == 200

    result = response.json()
    assert isinstance(result["answer"], str)
    assert result["answer"].strip()


def test_handles_unicode_question(api_client):
    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": "வருடாந்திர விடுப்பு எத்தனை நாட்கள்?"},
        timeout=90.0
    )

    assert response.status_code == 200

    result = response.json()
    assert isinstance(result["answer"], str)
    assert result["answer"].strip()


def test_handles_long_question(api_client):
    question = (
        "How many annual leave days are provided? "
        + ("Please explain the policy. " * 300)
    )

    response = api_client.post(
        RAG_CHAT_ENDPOINT,
        json={"question": question},
        timeout=90.0
    )

    assert response.status_code == 200

    result = response.json()
    assert isinstance(result["answer"], str)
    assert result["answer"].strip()

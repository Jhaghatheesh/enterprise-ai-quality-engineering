
import httpx
import pytest

from app.rag.rag_service import generate_rag_answer


@pytest.fixture
def mock_retrieved_chunks(monkeypatch):
    chunks = [
        {
            "text": "Employees receive 15 annual leave days per calendar year.",
            "metadata": {"section": "1. Annual Leave"},
            "distance": 0.2
        }
    ]

    monkeypatch.setattr(
        "app.rag.rag_service.retrieve_relevant_chunks",
        lambda question, top_k: chunks
    )


def test_handles_llm_connection_failure(
    monkeypatch, mock_retrieved_chunks
):
    def simulate_connection_failure(*args, **kwargs):
        raise httpx.ConnectError("Connection refused")

    monkeypatch.setattr(
        "app.rag.rag_service.httpx.post",
        simulate_connection_failure
    )

    with pytest.raises(
        RuntimeError,
        match="RAG answer generation failed"
    ):
        generate_rag_answer("How many annual leave days?")


def test_handles_llm_timeout(
    monkeypatch, mock_retrieved_chunks
):
    def simulate_timeout(*args, **kwargs):
        raise httpx.TimeoutException("Request timed out")

    monkeypatch.setattr(
        "app.rag.rag_service.httpx.post",
        simulate_timeout
    )

    with pytest.raises(
        RuntimeError,
        match="RAG answer generation failed"
    ):
        generate_rag_answer("How many annual leave days?")


def test_handles_llm_http_error(
    monkeypatch, mock_retrieved_chunks
):
    def simulate_server_error(*args, **kwargs):
        request = httpx.Request(
            "POST",
            "http://localhost:11434/api/chat"
        )
        response = httpx.Response(
            500,
            request=request
        )
        raise httpx.HTTPStatusError(
            "Internal Server Error",
            request=request,
            response=response
        )

    monkeypatch.setattr(
        "app.rag.rag_service.httpx.post",
        simulate_server_error
    )

    with pytest.raises(
        RuntimeError,
        match="RAG answer generation failed"
    ):
        generate_rag_answer("How many annual leave days?")


def test_handles_empty_llm_response(
    monkeypatch, mock_retrieved_chunks
):
    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "   "
                }
            }

    monkeypatch.setattr(
        "app.rag.rag_service.httpx.post",
        lambda *args, **kwargs: MockResponse()
    )

    with pytest.raises(
        RuntimeError,
        match="Qwen returned an empty answer"
    ):
        generate_rag_answer("How many annual leave days?")


import pytest

from app.rag.document_loader import load_policy_document
from app.rag.chunker import chunk_document


@pytest.fixture
def chunks():
    document = load_policy_document()
    return chunk_document(document)


def test_chunk_count(chunks):
    assert len(chunks) == 5


def test_chunk_ids_are_unique(chunks):
    chunk_ids = [chunk["chunk_id"] for chunk in chunks]

    assert len(chunk_ids) == len(set(chunk_ids))


def test_all_policy_sections_exist(chunks):
    expected_sections = [
        "1. Annual Leave",
        "2. Sick Leave",
        "3. Casual Leave",
        "4. Leave Carry Forward",
        "5. Leave Approval"
    ]

    actual_sections = [chunk["section"] for chunk in chunks]

    assert actual_sections == expected_sections


def test_sick_leave_content_is_preserved(chunks):
    sick_leave_chunk = next(
        chunk for chunk in chunks
        if chunk["section"] == "2. Sick Leave"
    )

    assert "10 sick leave days" in sick_leave_chunk["text"]
    assert "medical certificate" in sick_leave_chunk["text"]


def test_annual_leave_content_is_preserved(chunks):
    annual_leave_chunk = next(
        chunk for chunk in chunks
        if chunk["section"] == "1. Annual Leave"
    )

    assert "15 annual leave days" in annual_leave_chunk["text"]
    assert "manager approval" in annual_leave_chunk["text"]

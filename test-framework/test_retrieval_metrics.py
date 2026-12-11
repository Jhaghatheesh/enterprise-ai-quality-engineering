
import pytest

from utils.retrieval_metrics import (
    precision_at_k,
    recall_at_k
)

def test_precision_at_3():
    retrieved = [
        "2. Sick Leave",
        "1. Annual Leave",
        "5. Leave Approval"
    ]

    relevant = ["2. Sick Leave"]

    result = precision_at_k(retrieved, relevant, 3)

    assert result == pytest.approx(1 / 3)


def test_recall_at_3():
    retrieved = [
        "2. Sick Leave",
        "1. Annual Leave",
        "5. Leave Approval"
    ]

    relevant = ["2. Sick Leave"]

    result = recall_at_k(retrieved, relevant, 3)

    assert result == 1.0


def test_precision_when_all_results_are_relevant():
    retrieved = [
        "2. Sick Leave",
        "1. Annual Leave"
    ]

    relevant = [
        "2. Sick Leave",
        "1. Annual Leave"
    ]

    result = precision_at_k(retrieved, relevant, 2)

    assert result == 1.0


def test_recall_when_some_relevant_documents_are_missing():
    retrieved = [
        "2. Sick Leave",
        "1. Annual Leave"
    ]

    relevant = [
        "2. Sick Leave",
        "1. Annual Leave",
        "3. Casual Leave",
        "4. Leave Carry Forward"
    ]

    result = recall_at_k(retrieved, relevant, 2)

    assert result == 0.5


@pytest.mark.parametrize("k", [0, -1])
def test_precision_rejects_invalid_k(k):
    with pytest.raises(ValueError, match="k must be greater than 0"):
        precision_at_k(["2. Sick Leave"], ["2. Sick Leave"], k)


@pytest.mark.parametrize("k", [0, -1])
def test_recall_rejects_invalid_k(k):
    with pytest.raises(ValueError, match="k must be greater than 0"):
        recall_at_k(["2. Sick Leave"], ["2. Sick Leave"], k)


def test_recall_rejects_empty_relevant_sections():
    with pytest.raises(ValueError, match="Relevant sections cannot be empty"):
        recall_at_k(["2. Sick Leave"], [], 3)

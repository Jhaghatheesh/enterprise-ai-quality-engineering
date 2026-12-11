
import pytest

from app.rag.query_decomposer import decompose_query


def test_decompose_multi_part_question():

    question = (
        "How many annual leave days are provided, "
        "how many can be carried forward, "
        "and who approves leave?"
    )

    result = decompose_query(question)

    expected = [
        "How many annual leave days are provided",
        "how many can be carried forward",
        "who approves leave"
    ]

    assert result == expected


def test_single_question_is_not_decomposed():

    question = "How many sick leave days are available?"

    result = decompose_query(question)

    assert result == [question]


@pytest.mark.parametrize("question", ["", "   ", None])
def test_empty_question_is_rejected(question):

    with pytest.raises(ValueError, match="Question cannot be empty"):
        decompose_query(question)

import pytest

from app.services.chunking.text_chunker import split_sentences

from app.services.chunking.text_chunker import build_chunks

from app.services.chunking.text_chunker import split_into_paragraphs

from app.services.chunking.text_chunker import chunk_document


def test_chunk_document_multiple_paragraphs():
    text = (
        "First paragraph contains useful information.\n\n"
        "Second paragraph contains additional information."
    )

    result = chunk_document(text, chunk_size=500)

    assert len(result) == 2
    assert "First paragraph" in result[0]
    assert "Second paragraph" in result[1]


def test_chunk_document_preserves_paragraph_order():
    text = (
        "Experience at ABC Technologies.\n\n"
        "Skills include Python and FastAPI.\n\n"
        "Education in Computer Science."
    )

    result = chunk_document(text, chunk_size=500)

    assert len(result) == 3
    assert "Experience" in result[0]
    assert "Skills" in result[1]
    assert "Education" in result[2]


def test_chunk_document_empty_input():
    assert chunk_document("") == []


def test_chunk_document_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_document("Some text.", chunk_size=0)


def test_chunk_document_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_document("Some text.", chunk_size=100, overlap=100)


def test_chunk_document_invalid_tolerance():
    with pytest.raises(ValueError):
        chunk_document("Some text.", tolerance=1.5)


def test_split_multiple_paragraphs():
    text = (
        "Experience:\n"
        "Worked at ABC Technologies for 3 years.\n\n"
        "Skills:\n"
        "Python, FastAPI, PostgreSQL."
    )

    result = split_into_paragraphs(text)

    assert len(result) == 2
    assert result[0]["paragraph_index"] == 0
    assert result[1]["paragraph_index"] == 1


def test_split_sentences_inside_paragraph():
    text = "I know Python. I also know FastAPI."

    result = split_into_paragraphs(text)

    assert result[0]["sentences"] == [
        "I know Python.",
        "I also know FastAPI.",
    ]


def test_paragraph_labels_are_none():
    text = "Experience details.\n\nSkills details."

    result = split_into_paragraphs(text)

    assert result[0]["label"] is None
    assert result[1]["label"] is None


def test_skip_empty_paragraphs():
    text = "First paragraph.\n\n\n\nSecond paragraph."

    result = split_into_paragraphs(text)

    assert len(result) == 2
    assert result[0]["paragraph_index"] == 0
    assert result[1]["paragraph_index"] == 1


def test_windows_line_endings():
    text = "First paragraph.\r\n\r\nSecond paragraph."

    result = split_into_paragraphs(text)

    assert len(result) == 2


@pytest.mark.parametrize("text", ["", "   ", "\n\n", "\t\n  "])
def test_empty_input(text):
    assert split_into_paragraphs(text) == []

def test_build_chunks_respects_max_size():
    sentences = [
        "A" * 200,
        "B" * 200,
        "C" * 200,
    ]

    chunks = build_chunks(sentences, chunk_size=500)

    assert len(chunks) == 2
    assert len(chunks[0]) == 401
    assert len(chunks[1]) == 200


def test_split_sentences():
    text = (
        "Worked at ABC Technologies for 3 years. "
        "Developed APIs using Python and FastAPI! "
        "Managed PostgreSQL databases?"
    )

    result = split_sentences(text)

    assert len(result) == 3
    assert result[0].endswith(".")
    assert result[1].endswith("!")
    assert result[2].endswith("?")


def test_split_sentences_empty_text():
    assert split_sentences("") == []


def test_split_sentences_single_sentence():
    text = "Developed APIs using Python."
    assert split_sentences(text) == [text]
def test_split_sentences_with_abbreviation():
    text = "Dr. Smith worked at ABC Technologies. He developed APIs."

    result = split_sentences(text)

    assert result == [
        "Dr. Smith worked at ABC Technologies.",
        "He developed APIs."
    ]


def test_split_sentences_with_decimal():
    text = "The model achieved 3.14 accuracy. It performed well."

    result = split_sentences(text)

    assert result == [
        "The model achieved 3.14 accuracy.",
        "It performed well."
    ]

import re
from typing import List, Optional, TypedDict

# 1. Regex constants
_PARAGRAPH_BOUNDARY = re.compile(r"\n\s*\n+")
_SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+")

class Paragraph(TypedDict):
    paragraph_index: int
    label: Optional[str]
    sentences: List[str]


def _split_sentences(paragraph: str) -> List[str]:
    normalized = re.sub(r"\s+", " ", paragraph).strip()

    return [
        sentence.strip()
        for sentence in _SENTENCE_BOUNDARY.split(normalized)
        if sentence.strip()
    ]


def split_into_paragraphs(text: str) -> List[Paragraph]:
    if not text or not text.strip():
        return []

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    paragraphs: List[Paragraph] = []

    for raw in _PARAGRAPH_BOUNDARY.split(text):
        stripped = raw.strip()

        if not stripped:
            continue

        paragraphs.append({
            "paragraph_index": len(paragraphs),
            "label": None,
            "sentences": _split_sentences(stripped),
        })

    return paragraphs



def split_sentences(text: str) -> list[str]:
    if not text or not text.strip():
        return []

    abbreviations = r"\b(Dr|Mr|Mrs|Ms|Prof|Sr|Jr)"

    protected_text = re.sub(
        abbreviations + r"\.",
        r"\1<prd>",
        text.strip(),
        flags=re.IGNORECASE,
    )

    sentences = re.split(r"(?<=[.!?])\s+", protected_text)

    return [
        sentence.strip().replace("<prd>", ".")
        for sentence in sentences
        if sentence.strip()
    ]

def build_chunks(
    sentences: list[str],
    chunk_size: int = 500,
    tolerance: float = 0.10,
) -> list[str]:

    max_size = int(chunk_size * (1 + tolerance))

    chunks = []
    current_chunk = ""

    for sentence in sentences:

        if not current_chunk:
            current_chunk = sentence
            continue

        combined = current_chunk + " " + sentence

        if len(combined) <= max_size:
            current_chunk = combined
        else:
            chunks.append(current_chunk)
            current_chunk = sentence

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size"
        )

    if not text or not text.strip():
        return []

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        if not current_chunk:
            current_chunk = paragraph
            continue

        combined_length = len(current_chunk) + 2 + len(paragraph)

        if combined_length <= chunk_size:
            current_chunk += "\n\n" + paragraph

        else:
            chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks

def chunk_document(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
    tolerance: float = 0.10,
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size")

    if not 0 <= tolerance <= 1:
        raise ValueError("Tolerance must be between 0 and 1")

    paragraphs = split_into_paragraphs(text)

    if not paragraphs:
        return []

    paragraph_chunks = []

    for paragraph in paragraphs:
        sentences = paragraph["sentences"]

        if not sentences:
            continue

        chunks = build_chunks(
            sentences,
            chunk_size=chunk_size,
            tolerance=tolerance,
        )

        paragraph_chunks.extend(chunks)

    # Apply sentence-aware overlap between adjacent chunks.
    final_chunks = []

    for index, chunk in enumerate(paragraph_chunks):
        if index == 0 or overlap == 0:
            final_chunks.append(chunk)
            continue

        previous_sentences = split_sentences(paragraph_chunks[index - 1])
        overlap_text = ""

        for sentence in reversed(previous_sentences):
            candidate = (
                sentence if not overlap_text
                else sentence + " " + overlap_text
            )

            if len(candidate) > overlap:
                break

            overlap_text = candidate

        if overlap_text:
            final_chunks.append(overlap_text + " " + chunk)
        else:
            final_chunks.append(chunk)

    return final_chunks

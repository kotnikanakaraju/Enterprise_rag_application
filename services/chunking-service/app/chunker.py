"""Recursive character-based text splitter with configurable overlap."""
import uuid
from common.models import DocumentChunk

DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def _split_text_no_overlap(text: str, chunk_size: int, separators: list[str]) -> list[str]:
    """Recursively splits text into chunks <= chunk_size, without applying overlap.
    Overlap must be applied exactly once, by the caller, after the full recursive
    split completes - applying it at every recursion level would stack it multiple
    times for text that requires nested splitting."""
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    separator = separators[0] if separators else ""
    next_separators = separators[1:] if len(separators) > 1 else [""]

    parts = text.split(separator) if separator else list(text)

    chunks: list[str] = []
    current = ""
    for part in parts:
        candidate = current + (separator if current else "") + part
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(current)
            if len(part) > chunk_size:
                chunks.extend(_split_text_no_overlap(part, chunk_size, next_separators))
                current = ""
            else:
                current = part

    if current:
        chunks.append(current)

    return chunks


def _apply_overlap(chunks: list[str], chunk_overlap: int) -> list[str]:
    if chunk_overlap <= 0 or len(chunks) <= 1:
        return chunks
    overlapped = [chunks[0]]
    for i in range(1, len(chunks)):
        prev_tail = chunks[i - 1][-chunk_overlap:]
        overlapped.append(prev_tail + chunks[i])
    return overlapped


def chunk_document(
    document_id: str,
    tenant_id: str,
    text: str,
    metadata: dict,
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list[DocumentChunk]:
    raw_chunks = _split_text_no_overlap(text.strip(), chunk_size, DEFAULT_SEPARATORS)
    raw_chunks = _apply_overlap(raw_chunks, chunk_overlap)
    return [
        DocumentChunk(
            chunk_id=str(uuid.uuid4()),
            document_id=document_id,
            tenant_id=tenant_id,
            text=chunk_text,
            metadata=metadata,
            chunk_index=idx,
        )
        for idx, chunk_text in enumerate(raw_chunks)
        if chunk_text.strip()
    ]

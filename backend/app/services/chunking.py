from __future__ import annotations

import re


def clean_text(text: str) -> str:
    text = text.replace('\r\n', '\n')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 160) -> list[str]:
    """Paragraph-aware character chunking with overlap.

    It first packs paragraphs into chunks, then splits unusually long paragraphs.
    The overlap preserves context across chunk boundaries.
    """
    if chunk_size <= overlap:
        raise ValueError('chunk_size must be larger than overlap')

    text = clean_text(text)
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    chunks: list[str] = []
    current = ''

    def flush(value: str) -> None:
        value = value.strip()
        if value:
            chunks.append(value)

    for paragraph in paragraphs:
        if len(paragraph) > chunk_size:
            flush(current)
            current = ''
            step = chunk_size - overlap
            for start in range(0, len(paragraph), step):
                part = paragraph[start:start + chunk_size].strip()
                if part:
                    chunks.append(part)
                if start + chunk_size >= len(paragraph):
                    break
            continue

        candidate = paragraph if not current else f'{current}\n\n{paragraph}'
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            flush(current)
            tail = current[-overlap:].strip() if current else ''
            current = f'{tail}\n\n{paragraph}'.strip() if tail else paragraph

    flush(current)
    return chunks

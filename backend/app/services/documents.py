from __future__ import annotations

from pathlib import Path

from backend.app.services.chunking import chunk_text


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    metadata: dict[str, str] = {}
    if not text.startswith('---\n'):
        return metadata, text
    end = text.find('\n---\n', 4)
    if end == -1:
        return metadata, text
    frontmatter = text[4:end]
    body = text[end + 5:]
    for line in frontmatter.splitlines():
        if ':' in line:
            key, value = line.split(':', 1)
            metadata[key.strip()] = value.strip().strip('"').strip("'")
    return metadata, body


def load_knowledge_documents(directory: Path) -> list[dict]:
    documents: list[dict] = []
    for path in sorted(directory.glob('*.md')):
        raw = path.read_text(encoding='utf-8')
        metadata, body = parse_frontmatter(raw)
        title = metadata.get('title', path.stem.replace('_', ' ').title())
        for index, chunk in enumerate(chunk_text(body)):
            documents.append({
                'id': f'{path.stem}-{index:03d}',
                'text': chunk,
                'metadata': {
                    'title': title,
                    'source': path.name,
                    'document_type': metadata.get('document_type', 'reference'),
                    'scope': metadata.get('scope', 'global'),
                    'supplier_id': metadata.get('supplier_id', ''),
                    'chunk_index': index,
                },
            })
    return documents

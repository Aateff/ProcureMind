from backend.app.services.chunking import chunk_text


def test_chunking_preserves_content_and_limits_size():
    text = ('Alpha sentence. ' * 70) + '\n\n' + ('Beta sentence. ' * 70)
    chunks = chunk_text(text, chunk_size=400, overlap=50)
    assert len(chunks) > 2
    assert all(len(chunk) <= 450 for chunk in chunks)
    assert any('Alpha' in chunk for chunk in chunks)
    assert any('Beta' in chunk for chunk in chunks)

from backend.app.services.documents import parse_frontmatter


def test_frontmatter_parser():
    metadata, body = parse_frontmatter('---\ntitle: Demo\nscope: global\n---\nBody text')
    assert metadata['title'] == 'Demo'
    assert metadata['scope'] == 'global'
    assert body.strip() == 'Body text'

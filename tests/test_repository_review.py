import json
from pathlib import Path
from ui.services import code_review


def test_repository_review_batches_files_and_combines_findings(tmp_path, monkeypatch):
    for index in range(3):
        (tmp_path / f'module_{index}.py').write_text(f'def function_{index}():\n    return {index}\n', encoding='utf-8')
    calls = []
    def fake_review(source, path, provider=None, model=None):
        calls.append(path)
        return json.dumps({'summary': 'checked', 'findings': [{'severity': 'low', 'title': f'finding {path}', 'location': 'L1'}]})
    monkeypatch.setattr(code_review, 'review_source', fake_review)
    result = code_review.review_repository(str(tmp_path), max_files=2)
    assert result['files_reviewed'] == 3
    assert result['batches'] == 2
    assert len(result['findings']) == 3
    assert len(calls) == 3


def test_repository_review_caps_large_file_selection(tmp_path):
    for index in range(161):
        (tmp_path / f'module_{index}.py').write_text('x = 1\n', encoding='utf-8')
    try:
        code_review.review_repository(str(tmp_path))
    except ValueError as exc:
        assert '160 per run' in str(exc)
    else:
        raise AssertionError('Expected repository review file cap')

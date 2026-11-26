from evaluation.citations import audit_citations


def test_citation_audit_accepts_retrieved_file_and_overlapping_lines():
    sources = [{'file_path': 'src/auth.py', 'start_line': 10, 'end_line': 20}]
    result = audit_citations('Authentication is checked here [src/auth.py:L12-L15].', sources)
    assert result['valid_count'] == 1
    assert result['invalid_count'] == 0
    assert result['warnings'] == []


def test_citation_audit_flags_unknown_paths_and_ranges():
    result = audit_citations('See [missing.py:L2-L4].', [{'file_path': 'src/a.py', 'start_line': 1, 'end_line': 5}])
    assert result['invalid_count'] == 1
    assert result['warnings']


def test_citation_audit_warns_when_no_citations_exist():
    result = audit_citations('No inline references.', [])
    assert result['citations'] == []
    assert result['warnings']


def test_citation_audit_rejects_out_of_range_lines():
    result = audit_citations('See [src/auth.py:L30-L35].', [{'file_path': 'src/auth.py', 'start_line': 10, 'end_line': 20}])
    assert result['invalid_count'] == 1

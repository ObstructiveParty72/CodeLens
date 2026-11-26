from ingestion.repository import RepositoryScanner

def test_scanner_falls_back_to_text_when_grammar_is_unavailable(tmp_path):
    (tmp_path / "main.py").write_text("def hello():\n    return 'world'\n", encoding="utf-8")
    (tmp_path / "ignored.bin").write_bytes(b"\xff\xfe")
    files = RepositoryScanner().scan(str(tmp_path))
    assert len(files) == 1
    assert files[0]["path"] == "main.py"
    assert files[0]["content"].startswith("def hello")

def test_scanner_respects_file_count_limit(tmp_path):
    for i in range(5):
        (tmp_path / f'{i}.txt').write_text(f'file {i}', encoding='utf-8')
    files = RepositoryScanner(max_files=2).scan(str(tmp_path))
    assert len(files) == 2

import pytest
from ingestion.chunker import CodeChunker

def test_invalid_overlap_is_rejected():
    with pytest.raises(ValueError):
        CodeChunker(max_lines=10, line_overlap=10)

def test_text_chunks_cover_all_lines_and_stable_ids():
    text = "\n".join(f"line {i}" for i in range(1, 101))
    chunker = CodeChunker(max_lines=20, line_overlap=5)
    file = {"path": "src/a.py", "language": "python", "content": text}
    first = chunker.create_chunks([file])
    second = chunker.create_chunks([file])
    assert [c["chunk_id"] for c in first] == [c["chunk_id"] for c in second]
    assert first[0]["metadata"]["start_line"] == 1
    assert first[-1]["metadata"]["end_line"] == 100
    assert all(c["content"] for c in first)

def test_empty_files_create_no_chunks():
    assert CodeChunker().create_chunks([{"path": "empty.py", "content": "  "}]) == []

from ingestion.pipeline import IngestionPipeline

def test_local_repository_ingestion_to_chunks(tmp_path):
    (tmp_path / 'service.py').write_text('def authenticate(token):\n    return token is not None\n', encoding='utf-8')
    (tmp_path / 'README.md').write_text('# Demo\n\nAuthentication service.\n', encoding='utf-8')
    result = IngestionPipeline().ingest(str(tmp_path))
    assert result['repository_path'] == str(tmp_path.resolve())
    assert len(result['files']) == 2
    assert result['chunks']
    assert all(chunk['metadata']['file_path'] in {'service.py', 'README.md'} for chunk in result['chunks'])

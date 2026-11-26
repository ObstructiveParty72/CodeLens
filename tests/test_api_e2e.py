from fastapi.testclient import TestClient
import backend.main as api


def test_api_root_and_protected_query(monkeypatch):
    client = TestClient(api.app)
    assert client.get('/').status_code == 200
    monkeypatch.delenv('CODELENS_API_KEY', raising=False)
    response = client.post('/query', json={'question': 'Where is auth?'})
    assert response.status_code == 503

    monkeypatch.setenv('CODELENS_API_KEY', 'test-key')
    class FakeRAG:
        def __init__(self, **kwargs): pass
        def answer(self, question, top_k):
            return {'question': question, 'answer': 'Found in auth.py', 'sources': []}
    monkeypatch.setattr(api, 'RAGPipeline', FakeRAG)
    response = client.post('/query', headers={'X-API-Key': 'test-key'}, json={'question': 'Where is auth?'})
    assert response.status_code == 200
    assert response.json()['answer'] == 'Found in auth.py'


def test_analyze_endpoint_does_not_return_source_contents(monkeypatch, tmp_path):
    monkeypatch.setenv('CODELENS_API_KEY', 'test-key')
    monkeypatch.setenv('CODELENS_ALLOWED_ROOTS', str(tmp_path))
    class FakePipeline:
        def ingest(self, target):
            return {'repository_path': target, 'files': [
                {'path': 'secret.py', 'language': 'python', 'size': 20, 'content': 'SECRET_SOURCE', 'parse_error': None}
            ], 'chunks': [{'content': 'SECRET_SOURCE'}]}
    monkeypatch.setattr(api, 'IngestionPipeline', FakePipeline)
    response = TestClient(api.app).post('/repository/analyze', headers={'X-API-Key': 'test-key'},
                                       json={'repo_url_or_path': str(tmp_path)})
    assert response.status_code == 200
    assert 'SECRET_SOURCE' not in response.text
    assert response.json()['total_files'] == 1


def test_local_repository_allowlist(tmp_path, monkeypatch):
    allowed = tmp_path / 'allowed'
    denied = tmp_path / 'denied'
    allowed.mkdir(); denied.mkdir()
    monkeypatch.setenv('CODELENS_ALLOWED_ROOTS', str(allowed))
    assert api.validate_repository_target(str(allowed)) == str(allowed.resolve())
    from fastapi import HTTPException
    try:
        api.validate_repository_target(str(denied))
    except HTTPException as exc:
        assert exc.status_code == 403
    else:
        raise AssertionError('Expected disallowed path to be rejected')


def test_index_and_job_endpoints_with_offline_worker_fakes(monkeypatch, tmp_path):
    monkeypatch.setenv('CODELENS_API_KEY', 'test-key')
    monkeypatch.setenv('CODELENS_ALLOWED_ROOTS', str(tmp_path))
    class FakeIndexer:
        def __init__(self, collection_name): self.collection_name = collection_name
        def index_repository(self, target, recreate_collection=False):
            return {'repository_path': target, 'files': 1, 'chunks': 2}
    monkeypatch.setattr(api, 'RepositoryIndexer', FakeIndexer)
    client = TestClient(api.app)
    headers = {'X-API-Key': 'test-key'}
    indexed = client.post('/repository/index', headers=headers,
                          json={'repo_url_or_path': str(tmp_path), 'collection_name': 'demo'})
    assert indexed.status_code == 200
    assert indexed.json()['chunks'] == 2

    monkeypatch.setattr(api, 'submit_index_job', lambda *args, **kwargs: 'job-123')
    monkeypatch.setattr(api, 'get_job', lambda job_id: {'job_id': job_id, 'status': 'completed'})
    queued = client.post('/jobs/index', headers=headers,
                         json={'repo_url_or_path': str(tmp_path), 'collection_name': 'demo'})
    assert queued.status_code == 200
    assert queued.json()['job_id'] == 'job-123'
    status = client.get('/jobs/job-123', headers=headers)
    assert status.json()['status'] == 'completed'


def test_health_endpoint_reports_dependency_state(monkeypatch):
    class FakeStore:
        def list_collections(self): return ['demo']
    monkeypatch.setattr(api, 'QdrantStore', FakeStore)
    response = TestClient(api.app).get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

import time
import ui.services.index_jobs as jobs


def test_index_job_persists_completion(tmp_path, monkeypatch):
    monkeypatch.setattr(jobs, '_DB_PATH', tmp_path / 'jobs.sqlite3')
    jobs._initialize()
    class FakeIndexer:
        def __init__(self, collection_name, client=None): pass
        def index_repository(self, repository, recreate_collection=False):
            return {'repository_path': repository, 'files': 2, 'chunks': 3}
    monkeypatch.setattr(jobs, 'RepositoryIndexer', FakeIndexer)
    job_id = jobs.submit_index_job('/repo', 'repo')
    deadline = time.monotonic() + 3
    item = jobs.get_job(job_id)
    while item['status'] in {'queued', 'running'} and time.monotonic() < deadline:
        time.sleep(0.01)
        item = jobs.get_job(job_id)
    assert item['status'] == 'completed'
    assert item['result']['chunks'] == 3
    assert any(j['job_id'] == job_id for j in jobs.list_jobs())

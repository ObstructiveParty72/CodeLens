import pytest
from ingestion.github_loader import GitHubLoader

def test_loader_rejects_non_github_urls_before_gitpython_is_needed(tmp_path):
    loader=GitHubLoader(base_path=tmp_path)
    with pytest.raises(ValueError, match='HTTPS GitHub'):
        loader.clone_repository('https://example.com/owner/repo.git')

def test_loader_requires_owner_and_repository(tmp_path):
    loader=GitHubLoader(base_path=tmp_path)
    with pytest.raises(ValueError, match='owner and repository'):
        loader.clone_repository('https://github.com/owner')

def test_loader_uses_owner_and_repo_to_avoid_name_collisions(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace
    class FakeRepo:
        @staticmethod
        def clone_from(url, path):
            path.mkdir(parents=True)
    monkeypatch.setitem(sys.modules, 'git', SimpleNamespace(Repo=FakeRepo))
    loader=GitHubLoader(base_path=tmp_path)
    path=loader.clone_repository('https://github.com/acme/service.git')
    assert path.endswith('acme_service')

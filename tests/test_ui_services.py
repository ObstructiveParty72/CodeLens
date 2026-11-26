from ui.services.dependency_graph import build_dependency_graph
from ui.services.auth import hash_password, verify_password
from ui.services.history import add_project, load_history


def test_dependency_graph_finds_python_and_js_imports(tmp_path):
    (tmp_path / "alpha.py").write_text("import beta\n")
    (tmp_path / "beta.py").write_text("VALUE = 1\n")
    (tmp_path / "main.ts").write_text("import { helper } from './helper';\n")
    (tmp_path / "helper.ts").write_text("export const helper = () => 1;\n")
    graph = build_dependency_graph(str(tmp_path))
    assert graph["metrics"]["files"] == 4
    assert { (e['source'], e['target']) for e in graph['edges'] } >= {('alpha.py','beta.py'),('main.ts','helper.ts')}


def test_dependency_graph_rejects_missing_directory(tmp_path):
    try:
        build_dependency_graph(str(tmp_path / "missing"))
    except ValueError as exc:
        assert "does not exist" in str(exc)
    else:
        raise AssertionError("Expected missing repository to fail")


def test_auth_password_hash_roundtrip():
    salt, digest = hash_password("a-long-test-password")
    assert verify_password("a-long-test-password", salt, digest)
    assert not verify_password("wrong-password", salt, digest)


def test_history_persistence(tmp_path):
    path = tmp_path / "history.json"
    history = {"projects": [], "qa": []}
    add_project(history, "/repo", "repo", 4, 10, path)
    saved = load_history(path)
    assert saved["projects"][0]["collection"] == "repo"
    assert saved["projects"][0]["chunks"] == 10

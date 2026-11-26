from types import SimpleNamespace
import pytest
from ingestion.naming import sanitize_collection_name
from retrieval.context_builder import ContextBuilder
from retrieval.retriever import CodeRetriever, _tokens


def test_sanitize_collection_name():
    assert sanitize_collection_name("My Repo / API") == "my_repo___api"
    assert sanitize_collection_name("!!!") == "codebase"


def test_context_builder_deduplicates_and_caps_size():
    payload = {"file_path": "a.py", "name": "f", "type": "function", "start_line": 1, "end_line": 2, "content": "def f(): pass"}
    class Result:
        def __init__(self, p): self.payload = p
    context = ContextBuilder(max_chars=1000).build([Result(payload), Result(payload)])
    assert context.count("Source: a.py") == 1


def test_context_builder_respects_budget():
    class Result:
        payload = {"file_path": "a.py", "name": "f", "type": "function", "start_line": 1, "end_line": 2, "content": "x" * 2000}
    context = ContextBuilder(max_chars=500).build([Result()])
    assert len(context) <= 520


def test_tokenizer_keeps_single_character_identifiers():
    assert "x" in _tokens("x = user.id")


def test_hybrid_retrieval_fuses_dense_and_lexical_results():
    dense = SimpleNamespace(id="dense", payload={"file_path": "a.py", "name": "login", "content": "def login(): pass"})
    lexical = SimpleNamespace(id="lex", payload={"file_path": "auth.py", "name": "JWT_SECRET", "content": "JWT_SECRET = 'x'"})
    class Embedder:
        def embed(self, texts): return [[0.1, 0.2]]
    class Store:
        def search(self, vector, limit): return [dense]
        def scroll(self, limit): return [dense, lexical]
    results = CodeRetriever(embedder=Embedder(), vector_store=Store()).retrieve("JWT_SECRET", top_k=2)
    assert results[0].payload["name"] == "JWT_SECRET"
    assert len(results) == 2


def test_retriever_rejects_nonpositive_top_k():
    class Embedder: pass
    class Store: pass
    with pytest.raises(ValueError):
        CodeRetriever(embedder=Embedder(), vector_store=Store()).retrieve("query", top_k=0)


def test_optional_reranker_reorders_candidates():
    first = SimpleNamespace(id='dense', payload={'name': 'other', 'content': 'unrelated', 'file_path': 'a.py'})
    second = SimpleNamespace(id='exact', payload={'name': 'wanted', 'content': 'wanted implementation', 'file_path': 'b.py'})
    class Embedder:
        def embed(self, texts): return [[0.1, 0.2]]
    class Store:
        def search(self, vector, limit): return [first, second]
        def scroll(self, limit): return []
    class Reranker:
        def predict(self, pairs): return [0.1, 0.9]
    results = CodeRetriever(embedder=Embedder(), vector_store=Store(), reranker=Reranker()).retrieve('find wanted', top_k=1)
    assert results[0].id == 'exact'

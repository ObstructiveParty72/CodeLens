from types import SimpleNamespace
from retrieval.rag_pipeline import RAGPipeline


def test_end_to_end_rag_with_offline_fakes():
    point = SimpleNamespace(id="p1", score=0.9, payload={
        "file_path": "auth.py", "name": "authenticate", "type": "function",
        "start_line": 10, "end_line": 15, "content": "def authenticate(token): return verify(token)"
    })
    class Retriever:
        def retrieve(self, query, top_k=5): return [point]
    class LLM:
        def generate(self, question, context):
            assert "auth.py" in context
            return "Authentication is implemented in authenticate()."
    pipeline = RAGPipeline(retriever=Retriever(), llm=LLM())
    result = pipeline.answer("Where is authentication?", top_k=3)
    assert "authenticate" in result["answer"]
    assert result["sources"][0]["file_path"] == "auth.py"


def test_rag_returns_helpful_empty_result():
    class Retriever:
        def retrieve(self, query, top_k=5): return []
    class LLM:
        def generate(self, question, context): raise AssertionError("LLM should not be called")
    result = RAGPipeline(retriever=Retriever(), llm=LLM()).answer("missing symbol")
    assert result["sources"] == []
    assert "No relevant" in result["answer"]

def test_empty_retrieval_does_not_require_llm_credentials(monkeypatch):
    import retrieval.rag_pipeline as module
    class Retriever:
        def retrieve(self, query, top_k=5): return []
    def forbidden_llm(**kwargs): raise AssertionError('LLM should be lazy for empty retrieval')
    monkeypatch.setattr(module, 'LLMClient', forbidden_llm)
    result = module.RAGPipeline(retriever=Retriever()).answer('question')
    assert result['sources'] == []

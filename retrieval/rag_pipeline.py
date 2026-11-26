"""Repository RAG orchestration with lazy LLM initialization."""
from retrieval.retriever import CodeRetriever
from retrieval.context_builder import ContextBuilder
from llm.client import LLMClient

class RAGPipeline:
    def __init__(self, collection_name="codebase", model=None, provider=None, client=None,
                 retriever=None, llm=None):
        self.collection_name = collection_name
        self.retriever = retriever or CodeRetriever(collection_name=collection_name, client=client)
        self.context_builder = ContextBuilder()
        self.llm = llm
        self._llm_config = {"provider": provider, "model": model}

    def answer(self, question: str, top_k: int = 5):
        results = self.retriever.retrieve(query=question, top_k=top_k)
        if not results:
            return {"question": question,
                    "answer": "No relevant code snippets were found. Check that the repository is indexed and try an exact symbol or file name.",
                    "sources": []}
        context = self.context_builder.build(results)
        if self.llm is None:
            self.llm = LLMClient(**self._llm_config)
        answer = self.llm.generate(question=question, context=context)
        sources = [{"file_path": r.payload.get("file_path"), "name": r.payload.get("name"),
                    "type": r.payload.get("type"), "start_line": r.payload.get("start_line"),
                    "end_line": r.payload.get("end_line"), "score": r.score,
                    "content": r.payload.get("content", "")} for r in results]
        from evaluation.citations import audit_citations
        citation_audit = audit_citations(answer, sources)
        return {"question": question, "answer": answer, "sources": sources,
                "citation_audit": citation_audit}

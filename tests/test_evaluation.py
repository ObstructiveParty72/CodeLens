from types import SimpleNamespace
from evaluation.metrics import evaluate_retrieval

def test_retrieval_metrics():
    class Retriever:
        def retrieve(self, question, top_k):
            return [SimpleNamespace(payload={'file_path':'wrong.py','name':'x'}),
                    SimpleNamespace(payload={'file_path':'auth.py','name':'login'}),
                    SimpleNamespace(payload={'file_path':'auth.py','name':'verify'})]
    result = evaluate_retrieval(Retriever(), [{'question':'auth?', 'relevant_files':['auth.py']}], k=3)
    assert result['queries'] == 1
    assert result['recall_at_k'] == 1.0
    assert result['mrr'] == 0.5
    assert result['precision_at_k'] == round(1/3, 4)

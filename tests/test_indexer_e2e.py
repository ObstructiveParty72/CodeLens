import hashlib
from ingestion.indexer import RepositoryIndexer

class FakePipeline:
    def ingest(self, repository):
        return {
            'repository_path': repository,
            'files': [{'path':'a.py','parse_error':None}],
            'chunks': [{'chunk_id':'chunk-1','content':'def f(): pass','metadata':{'file_path':'a.py'}}]
        }
class FakeEmbedder:
    def embed(self, texts, batch_size=32): return [[0.1,0.2,0.3] for _ in texts]
class FakeStore:
    def __init__(self): self.deleted=[]; self.uploaded=[]; self.created=[]
    def list_collections(self): return ['repo']
    def create_collection(self, vector_size, recreate=False): self.created.append((vector_size,recreate))
    def repository_points(self, repository_id): return [type('Point',(),{'id':'stale'})()]
    def add_chunks(self, chunks, embeddings): self.uploaded.extend(chunks)
    def delete_points(self, point_ids): self.deleted.extend(point_ids)
    def delete_repository(self, repository_id): self.deleted.append(repository_id)

def test_indexer_upserts_new_chunks_then_deletes_stale_points():
    store=FakeStore()
    indexer=RepositoryIndexer('repo', pipeline=FakePipeline(), embedder=FakeEmbedder(), store=store)
    result=indexer.index_repository('/tmp/example')
    assert result['chunks']==1
    assert store.created==[(3,False)]
    assert store.uploaded[0]['metadata']['repository_id']==hashlib.sha256(b'/tmp/example').hexdigest()
    assert store.deleted==['stale']

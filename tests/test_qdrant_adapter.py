from types import SimpleNamespace
import pytest
import vector_store.qdrant_store as module

class FakePointStruct:
    def __init__(self, **kwargs): self.__dict__.update(kwargs)
class FakeDistance: COSINE = 'cosine'
class FakeVectorParams:
    def __init__(self, size, distance): self.size=size; self.distance=distance
class FakeFilter:
    def __init__(self, must): self.must=must
class FakeFieldCondition:
    def __init__(self, key, match): self.key=key; self.match=match
class FakeMatchValue:
    def __init__(self, value): self.value=value
class FakePointIdsList:
    def __init__(self, points): self.points=points

class FakeClient:
    def __init__(self, size=3):
        self.size=size; self.upserts=[]; self.created=[]
    def get_collections(self): return SimpleNamespace(collections=[SimpleNamespace(name='repo')])
    def get_collection(self, name): return SimpleNamespace(config=SimpleNamespace(params=SimpleNamespace(vectors=SimpleNamespace(size=self.size))))
    def create_collection(self, name, vectors_config): self.created.append((name,vectors_config))
    def upsert(self, **kwargs): self.upserts.append(kwargs)

def fake_imports():
    return (None, FakeDistance, FakeVectorParams, FakePointStruct, FakeFilter,
            FakeFieldCondition, FakeMatchValue, FakePointIdsList)

def test_existing_collection_dimension_is_validated(monkeypatch):
    monkeypatch.setattr(module, '_qdrant_imports', fake_imports)
    store=module.QdrantStore(collection_name='repo', client=FakeClient(size=3))
    with pytest.raises(ValueError, match='dimension mismatch'):
        store.create_collection(vector_size=4)

def test_chunk_embedding_mismatch_is_rejected_before_upload():
    store=module.QdrantStore(collection_name='repo', client=FakeClient())
    with pytest.raises(ValueError, match='count mismatch'):
        store.add_chunks([{'chunk_id':'a','content':'x','metadata':{}}], [])

def test_chunk_upload_preserves_payload(monkeypatch):
    monkeypatch.setattr(module, '_qdrant_imports', fake_imports)
    client=FakeClient()
    store=module.QdrantStore(collection_name='repo', client=client)
    store.add_chunks([{'chunk_id':'a','content':'def f(): pass','metadata':{'file_path':'a.py'}}], [[0.1,0.2,0.3]])
    point=client.upserts[0]['points'][0]
    assert point.payload['file_path']=='a.py'
    assert point.vector==[0.1,0.2,0.3]

def test_chunk_point_id_is_a_deterministic_uuid():
    import uuid
    first = module.chunk_point_id('chunk-hash')
    assert first == module.chunk_point_id('chunk-hash')
    assert str(uuid.UUID(first)) == first

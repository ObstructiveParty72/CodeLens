import hashlib
from ingestion.naming import sanitize_collection_name



class RepositoryIndexer:
    def __init__(self, collection_name: str = "codebase", client=None,
                 pipeline=None, embedder=None, store=None):
        self.collection_name = sanitize_collection_name(collection_name)
        if pipeline is None:
            from ingestion.pipeline import IngestionPipeline
            pipeline = IngestionPipeline()
        if embedder is None:
            from embeddings.embedder import CodeEmbedder
            embedder = CodeEmbedder()
        if store is None:
            from vector_store.qdrant_store import QdrantStore
            store = QdrantStore(collection_name=self.collection_name, client=client)
        self.pipeline = pipeline
        self.embedder = embedder
        self.store = store

    def index_repository(self, repo_url_or_path: str, recreate_collection: bool = False):
        result = self.pipeline.ingest(repo_url_or_path)
        chunks = result["chunks"]
        repository_id = hashlib.sha256(str(result["repository_path"]).encode()).hexdigest()
        for chunk in chunks:
            # Namespace point identity by repository so identical relative paths/content
            # in two different repositories cannot overwrite each other in Qdrant.
            chunk["chunk_id"] = hashlib.sha256(f"{repository_id}:{chunk['chunk_id']}".encode()).hexdigest()
            chunk["metadata"]["repository_id"] = repository_id
        if not chunks:
            # Remove vectors for this repository when it now contains no indexable files.
            if self.collection_name in self.store.list_collections():
                self.store.delete_repository(repository_id)
            return {"repository_path": result["repository_path"], "files": len(result["files"]), "chunks": 0, "collection_name": self.collection_name, "repository_id": repository_id}
        embeddings = self.embedder.embed([c["content"] for c in chunks], batch_size=32)
        self.store.create_collection(vector_size=len(embeddings[0]), recreate=recreate_collection)
        # Replace only this repository's previous points; do not erase other repositories.
        # Upsert first; remove stale points only after every new batch succeeds.
        old_points = [] if recreate_collection else self.store.repository_points(repository_id)
        self.store.add_chunks(chunks, embeddings)
        from vector_store.qdrant_store import chunk_point_id
        current_ids = {chunk_point_id(c["chunk_id"]) for c in chunks}
        stale_ids = [point.id for point in old_points if str(point.id) not in current_ids]
        self.store.delete_points(stale_ids)
        return {"repository_path": result["repository_path"], "files": len(result["files"]), "chunks": len(chunks), "collection_name": self.collection_name, "repository_id": repository_id, "parse_errors": sum(bool(f.get("parse_error")) for f in result["files"])}

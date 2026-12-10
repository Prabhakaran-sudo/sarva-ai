import uuid
from qdrant_client import QdrantClient, models
from config.settings import S

_client = None


def client():
    global _client
    if _client is None:
        _client = (QdrantClient(url=S.QDRANT_URL, api_key=S.QDRANT_API_KEY or None)
                   if S.QDRANT_URL else QdrantClient(path=str(S.QDRANT_PATH)))
    return _client


def reset_collection(dim):
    c = client()
    if c.collection_exists(S.QDRANT_COLLECTION):
        c.delete_collection(S.QDRANT_COLLECTION)
    c.create_collection(S.QDRANT_COLLECTION,
                        vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE))


def upsert(items):
    """items: iterable of (key, vector, payload)."""
    client().upsert(S.QDRANT_COLLECTION, points=[
        models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL, k)), vector=v, payload=p)
        for k, v, p in items])


def search(vector, limit, sector=None):
    flt = (models.Filter(must=[models.FieldCondition(key="sector", match=models.MatchValue(value=sector))])
           if sector else None)
    return client().query_points(S.QDRANT_COLLECTION, query=vector, limit=limit,
                                 query_filter=flt, with_payload=True).points

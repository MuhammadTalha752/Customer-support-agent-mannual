"""
Run this ONCE to build the vector database: python knowledge/build_vector_db.py
Run it again any time you edit data/knowledge_base.json, to refresh the stored vectors.

Uses Qdrant in "local mode" -- it writes to a folder on disk, no separate
server or Docker container needed. This is the "store the vectors one time"
step: reads every entry from the JSON, converts each one into an embedding,
and saves those vectors to disk in data/qdrant_store/.
"""
import json
import os
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

KB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.json")
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "qdrant_store")
COLLECTION_NAME = "appinsnap_kb"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def build():
    with open(KB_PATH, "r", encoding="utf-8") as f:
        kb = json.load(f)

    model = SentenceTransformer(EMBEDDING_MODEL)
    embedding_dim = model.get_sentence_embedding_dimension()  # 384 for this model

    # path=DB_PATH -> local mode, writes to disk, no server needed
    client = QdrantClient(path=DB_PATH)

    # (re)create the collection fresh each time, so editing the JSON and
    # re-running always reflects the latest content
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=embedding_dim, distance=Distance.COSINE),
    )

    texts = [f"{item['topic']}. {item['content']}" for item in kb]
    vectors = model.encode(texts, normalize_embeddings=True)

    points = [
        PointStruct(
            id=i,
            vector=vectors[i].tolist(),
            payload={"topic": kb[i]["topic"], "content": kb[i]["content"]},
        )
        for i in range(len(kb))
    ]

    # This line is where the vectors actually get written to disk.
    client.upsert(collection_name=COLLECTION_NAME, points=points)

    print(f"Stored {len(kb)} entries into the Qdrant vector database at:\n  {DB_PATH}")


if __name__ == "__main__":
    build()
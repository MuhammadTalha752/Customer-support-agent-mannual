"""
RAG retriever -- queries the persistent Qdrant vector database built by
build_vector_db.py. Your typed question gets embedded on the spot, then
compared against the vectors already stored on disk in data/qdrant_store/.

IMPORTANT: run `python knowledge/build_vector_db.py` at least once before
using this file, or the vector database won't exist yet.
"""
import os
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "qdrant_store")
COLLECTION_NAME = "appinsnap_kb"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

_model = None
_client = None


def _get_client_and_model():
    global _model, _client
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    if _client is None:
        if not os.path.exists(DB_PATH):
            raise RuntimeError(
                "Vector database not found. Run this first:\n"
                "  python knowledge/build_vector_db.py"
            )
        _client = QdrantClient(path=DB_PATH)
    return _client, _model


def retrieve_answer(query: str, top_k: int = 3) -> list[dict]:
    """
    Embeds the query, compares it against the stored vectors, and returns
    the top_k closest matches. Each result: {"topic", "content", "score"}
    """
    client, model = _get_client_and_model()

    query_vector = model.encode(query, normalize_embeddings=True).tolist()

    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
    )
    hits = response.points

    results = []
    for hit in hits:
        score = round(hit.score, 3)  # cosine similarity, higher = more relevant
        if score <= 0.15:
            continue
        results.append({
            "topic": hit.payload["topic"],
            "content": hit.payload["content"],
            "score": score,
        })
    return results


def format_context_for_llm(results: list[dict]) -> str:
    """Turns retrieved chunks into a single context string to feed the LLM."""
    if not results:
        return "No relevant information found in the knowledge base."
    return "\n\n".join(f"[{r['topic']}]\n{r['content']}" for r in results)


if __name__ == "__main__":
    test_queries = [
        "What fintech services do you offer?",
        "Do you help with money transfers and digital payments?",
        "Can you help track vehicles and manage a delivery fleet?",
    ]
    for q in test_queries:
        print("\nQ:", q)
        for r in retrieve_answer(q):
            print(f"  ({r['score']}) {r['topic']}: {r['content'][:80]}...")
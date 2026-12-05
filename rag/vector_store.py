import numpy as np


def create_vector_index(embedding_chunks):
    """
    Create an in-memory NumPy vector index.
    Keeps the old function name temporarily
    to avoid breaking existing imports.
    """

    if not embedding_chunks:
        raise ValueError("No embedded chunks available.")

    vectors = np.asarray(
        [
            chunk["embedding"]
            for chunk in embedding_chunks
        ],
        dtype=np.float32
    )

    if vectors.ndim != 2:
        raise ValueError("Embeddings must be a 2D array.")

    if not np.all(np.isfinite(vectors)):
        raise ValueError("Embeddings contain invalid values.")

    # Normalize vectors for cosine similarity.
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)

    if np.any(norms == 0):
        raise ValueError("An embedding contains a zero vector.")

    vectors = vectors / norms

    return vectors


def search_vectors(index, query_embedding, top_k=5):
    """
    Search vectors using NumPy cosine similarity.
    Returns the same scores/indices structure as before.
    """

    if index is None or len(index) == 0:
        return {
            "scores": [],
            "indices": []
        }

    if top_k <= 0:
        return {
            "scores": [],
            "indices": []
        }

    query_vector = np.asarray(
        query_embedding,
        dtype=np.float32
    ).reshape(1, -1)

    if query_vector.shape[1] != index.shape[1]:
        raise ValueError("Query and document dimensions do not match.")

    query_norm = np.linalg.norm(query_vector)

    if query_norm == 0:
        raise ValueError("Query embedding is a zero vector.")

    query_vector = query_vector / query_norm

    scores = np.dot(index, query_vector.T).flatten()

    top_indices = np.argsort(scores)[::-1][:top_k]

    return {
        "scores": scores[top_indices].tolist(),
        "indices": top_indices.tolist()
    }


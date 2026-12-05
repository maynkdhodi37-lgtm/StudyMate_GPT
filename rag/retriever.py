
from rag.embedding import create_embeddings
from rag.vector_store import search_vectors


def retriever_relevent_chunks(
    question,
    vector_index,
    embedding_chunk,
    top_k=5
):
    """
    Retrieve the most relevant PDF chunks
    using TF-IDF and NumPy cosine similarity.
    """

    # Validate question.
    if not question or not question.strip():
        return []

    # Validate vector index and document chunks.
    if vector_index is None or not embedding_chunk:
        return []

    # Get the vectorizer fitted on the uploaded PDF.
    vectorizer = embedding_chunk[0].get("vectorizer")

    if vectorizer is None:
        raise ValueError(
            "PDF vectorizer is missing. Please process the PDF again."
        )

    # Transform the question using the same PDF vocabulary.
    query_embedding = create_embeddings(
        [question],
        vectorizer=vectorizer
    )[0]

    # Handle questions with no matching PDF vocabulary.
    if not any(query_embedding):
        return []

    # Search using NumPy cosine similarity.
    search_results = search_vectors(
        vector_index,
        query_embedding,
        top_k=top_k
    )

    results = []

    for score, index in zip(
        search_results["scores"],
        search_results["indices"]
    ):

        # Ignore irrelevant zero-score results.
        if score <= 0:
            continue

        # Validate chunk index.
        if index < 0 or index >= len(embedding_chunk):
            continue

        chunk = embedding_chunk[index]

        results.append({
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "score": float(score),
            "page": chunk.get("page")
        })

    return results


def build_context(retrieve_chunks):
    """
    Convert retrieved PDF chunks into context
    for the AI question-answering system.
    """

    if not retrieve_chunks:
        return ""

    context_parts = []

    for chunk in retrieve_chunks:

        page = chunk.get("page")
        chunk_id = chunk.get("chunk_id")
        text = chunk.get("text", "")

        if page is not None:
            context_parts.append(
                f"[PDF Page: {page} | Chunk: {chunk_id}]\n{text}"
            )

        else:
            context_parts.append(
                f"[Chunk: {chunk_id}]\n{text}"
            )

    return "\n\n".join(context_parts)

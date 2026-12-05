
from sklearn.feature_extraction.text import TfidfVectorizer

def create_embeddings(texts, vectorizer=None):
    if not texts:
        return []

    if vectorizer is None:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000
        )
        embeddings = vectorizer.fit_transform(texts).toarray()
        return embeddings, vectorizer

    embeddings = vectorizer.transform(texts).toarray()
    return embeddings


def create_chunk_embeddings(chunks):
    if not chunks:
        return []

    texts = [chunk["text"] for chunk in chunks]

    embeddings, vectorizer = create_embeddings(texts)

    results = []

    for chunk, embedding in zip(chunks, embeddings):
        item = {
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "embedding": embedding
        }

        if "page" in chunk:
            item["page"] = chunk["page"]

        results.append(item)

    # Store fitted vectorizer with the document chunks.
    if results:
        results[0]["vectorizer"] = vectorizer

    return results

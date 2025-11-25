import json
import numpy as np
from openai import OpenAI

client = OpenAI(api_key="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")
EMBEDDINGS_JSON = "document_embeddings.json"

# cosine similarity
def cosine(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# embed user query
def embed_query(query):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )
    return response.data[0].embedding

# search top-K chunks
def search(query, top_k=5, metadata_filter=None):
    with open(EMBEDDINGS_JSON, "r") as f:
        data = json.load(f)

    query_emb = embed_query(query)
    results = []

    for chunk in data:
        # metadata filter
        if metadata_filter:
            match = True
            for key, value in metadata_filter.items():
                if key not in chunk["metadata"] or chunk["metadata"][key] != value:
                    match = False
                    break
            if not match:
                continue

        score = cosine(query_emb, chunk["embedding"])
        results.append((score, chunk))

    results = sorted(results, key=lambda x: x[0], reverse=True)
    return [r[1] for r in results[:top_k]]

# test search
if __name__ == "__main__":
    top_chunks = search("Tell me about Egypt law risks", top_k=3, metadata_filter={"topic":"Egypt"})
    for chunk in top_chunks:
        print(chunk["filename"], chunk["chunk_id"], chunk["chunk_text"][:200])

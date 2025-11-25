import json
from openai import OpenAI
import re

INPUT_JSON = "processed_documents.json"
OUTPUT_JSON = "document_embeddings.json"

client = OpenAI(api_key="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")

def chunk_text_paragraphs(text, max_tokens=500):
    paragraphs = re.split(r'\n+', text)
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) <= max_tokens:
            current_chunk += para + "\n"
        else:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            current_chunk = para + "\n"

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def get_embedding(text):
    response = client.embeddings.create(
        model="text-embedding-3-large",
        input=text
    )
    return response.data[0].embedding


def embed_documents():
    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        documents = json.load(f)

    vector_store = []

    for doc in documents:
        filename = doc["filename"]
        text = doc["text"]
        metadata = doc["metadata"]

        print(f"Embedding: {filename}")

        chunks = chunk_text(text)

        for i, chunk in enumerate(chunks):
            if chunk.strip() == "":
                continue

            embedding = get_embedding(chunk)

            vector_store.append({
                "filename": filename,
                "chunk_id": i,
                "chunk_text": chunk,
                "embedding": embedding,
                "metadata": metadata
            })

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(vector_store, f, indent=4)

    print(f"\nSaved embeddings to {OUTPUT_JSON}")


if __name__ == "__main__":
    embed_documents()

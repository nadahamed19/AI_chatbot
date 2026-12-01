import json
from openai import OpenAI
import re
import os
from embedding import chunk_text
from dotenv import load_dotenv

load_dotenv()
INPUT_JSON = "processed_documents.json"
OUTPUT_JSON = "document_embeddings.json"

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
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

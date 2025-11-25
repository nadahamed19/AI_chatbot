import json
from openai import OpenAI
import re
import time
import os

CHUNK_DOCS_PER_RUN = 1    
TIME_LIMIT = 15          
PROGRESS_FILE = "progress.json"

client = OpenAI(api_key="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") 

def load_progress():
    if not os.path.exists(PROGRESS_FILE):
        return {"last_index": -1}
    with open(PROGRESS_FILE, "r") as f:
        return json.load(f)

def save_progress(index):
    with open(PROGRESS_FILE, "w") as f:
        json.dump({"last_index": index}, f)

def check_if_complete(input_file="processed_documents.json", output_file="document_embeddings.json"):
    """Check if all documents have been embedded. Exit early if complete."""
    
    if not os.path.exists(input_file):
        print(f"{input_file} not found. Creating a new one...")
        with open(input_file, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=4)

    # Create output file if not found
    elif not os.path.exists(output_file):
        print(f"{output_file} not found. Creating a new one...")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=4)
    else:        
        with open(input_file, "r", encoding="utf-8") as f:
            documents = json.load(f)
    
        progress = load_progress()
        last_index = progress["last_index"]
        total_docs = len(documents)
    
    
        if last_index >= total_docs - 1:
            print(f"All {total_docs} documents already embedded. Exiting.")
            return True
    
        print(f"Progress: {last_index + 1}/{total_docs} documents embedded. Continuing...")
        return False

# chunking by characters (reccommended for English)
def chunk_text(text, chunk_size=800, overlap=120):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

# chunk by paragraphs (recommended for Arabic)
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
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def embed_documents(input_file="processed_documents.json", output_file="document_embeddings.json"):
    with open(input_file, "r", encoding="utf-8") as f:
        documents = json.load(f)

    if os.path.exists(output_file):
        with open(output_file, "r", encoding="utf-8") as f:
            vector_store = json.load(f)
    else:
        vector_store = []

    progress = load_progress()
    last_index = progress["last_index"]

    start_idx = last_index + 1

    docs_to_process = documents[start_idx: start_idx + CHUNK_DOCS_PER_RUN]

    if not docs_to_process:
        print("All documents already embedded.")
        return
    
    start_time = time.time()

    for idx, doc in enumerate(docs_to_process, start=start_idx):
        
        if time.time() - start_time > TIME_LIMIT:
            print("Stopping early to avoid cPanel timeout.")
            break

        filename = doc["filename"]
        text = doc["text"]
        metadata = doc["metadata"]

        print(f"Embedding: {filename}")

        chunks = chunk_text_paragraphs(text)  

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
        
        save_progress(idx)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(vector_store, f, indent=4, ensure_ascii=False)

        print(f"Saved embeddings to {output_file}")
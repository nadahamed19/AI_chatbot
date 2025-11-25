import os
import json
import fitz  # PyMuPDF
import re

PDF_FOLDER = "pdfs/"
OUTPUT_JSON = "processed_documents.json"


def extract_text_from_pdf(file_path):
    text = ""
    doc = fitz.open(file_path)
    for page in doc:
        page_text = page.get_text("text")  # "text" ensures proper Arabic extraction
        if page_text:
            text += page_text + "\n"
    return text


def extract_metadata(text, filename):
    metadata = {
        "filename": filename,
        "document_type": "PDF",
        "topic": "general",
        "keywords": []
    }

    # Example topic detection
    if re.search(r"\bcustomers\b|\begy\b", text, re.I):
        metadata["topic"] = "Egypt"
    elif re.search(r"\bKSA\b|\bSaudi\b", text, re.I):
        metadata["topic"] = "KSA"

    # Example keyword extraction
    important_terms = ["risk", "law", "case", "lawyer", "client", "money"]
    metadata["keywords"] = [kw for kw in important_terms if kw in text.lower()]

    return metadata


def process_documents():
    documents = []

    for filename in os.listdir(PDF_FOLDER):
        if filename.endswith(".pdf"):
            path = os.path.join(PDF_FOLDER, filename)
            print(f"Processing: {filename}")

            text = extract_text_from_pdf(path)
            metadata = extract_metadata(text, filename)

            documents.append({
                "filename": filename,
                "text": text,
                "metadata": metadata
            })

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(documents, f, indent=4, ensure_ascii=False)

    print(f"\nSaved processed documents to {OUTPUT_JSON}")


if __name__ == "__main__":
    process_documents()

# 📄 RAG PDF Question-Answering System 🤖

A FastAPI-based Retrieval-Augmented Generation (RAG) system for querying PDF documents and generating answers using OpenAI embeddings and chat models, protected with Bearer token authentication and environment variables.

## 🧠 System Overview

### 📂 Document Processing & Embeddings
- **Text Extraction (`extraction.py`)**: Extracts text from PDF files (`pdfs/`) for indexing.
- **Embeddings Creation (`embedding.py`)**: Generates vector embeddings for document chunks and saves them locally (`document_embeddings.json`).

### 🔍 Search & Question Answering
- **Semantic Search (`search.py`)**: Searches stored embeddings using cosine similarity to retrieve the most relevant chunks.
- **Answer & Sessions (`answer.py`)**: Generates context-based responses and manages chat sessions (`chat_sessions.json`).

### 🌐 API & Client
- **FastAPI Server (`main.py`)**: Handles API requests, Bearer token verification, and session/query endpoints.
- **Example Client (`ex.py`)**: Shows how to send authenticated requests to the API.

## 📐 Architecture Diagram

```mermaid
flowchart LR
    PDF[PDF Documents] --> EXT[extraction.py]
    EXT --> EMB[embedding.py]
    EMB --> STORE[(document_embeddings.json)]

    CLIENT[Client / ex.py] -->|Bearer Token| API[main.py]
    API --> SEARCH[search.py]
    STORE --> SEARCH
    SEARCH --> ANS[answer.py]
    ANS --> RES[Response]
```

## 🚀 Setup Instructions

### 🔧 Requirements & Environment

| Component | Details |
| :--- | :--- |
| **Python** | Python 3.10+ (`venv`) |
| **Backend** | FastAPI & Uvicorn |
| **OpenAI API** | `OPENAI_API_KEY` in `.env` |
| **Authentication** | `API_BEARER_TOKEN` in `.env` (`Authorization: Bearer <token>`) |

### 💻 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/nadahamed19/AI_chatbot.git
   cd AI_chatbot
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure `.env`**
   ```bash
   cp .env.example .env
   ```
   Add your keys inside `.env` (never commit `.env`):
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   API_BEARER_TOKEN=your_bearer_token_here
   ```

### ▶️ Run the Server

```bash
uvicorn main:app --reload
```

## 📦 Future Extensions

- ✅ Environment-based configuration (`.env` / `.env.example`)
- ✅ Semantic search and session-based QA
- ✅ Persistent vector database support
- ✅ Streaming responses
- ✅ Source page citations
- ✅ Automated tests

## 🤝 Contributing

We welcome all contributions!
To get started:

```text
1. Fork this repository
2. Create your feature branch: git checkout -b feature/YourFeature
3. Commit your changes: git commit -m "Add new feature"
4. Push to the branch: git push origin feature/YourFeature
5. Open a Pull Request ✅
```

## 🙌 Author

**Nada Mohamed**  
🔗 [GitHub](https://github.com/nadahamed19)
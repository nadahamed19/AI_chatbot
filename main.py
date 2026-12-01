from fastapi import FastAPI, Query, Header, HTTPException
from pydantic import BaseModel
from typing import Optional
import extraction
import embedding
from answer import answer_question, session_manager
import os
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="RAG PDF QA System")
session_auth = os.getenv("API_BEARER_TOKEN")
class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3
    topic: Optional[str] = None  
    session_id: Optional[str] = "default"

class ClearRequest(BaseModel): 
    session_id: str

class SessionRequest(BaseModel): 
    session_id: str

def verify_auth(authorization: str):

    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format. Use: Bearer <token>")
    
    token = authorization.replace("Bearer ", "").strip()
    
    if token != session_auth:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    
    return True


@app.post("/ingest")
def ingest_documents():
    if embedding.check_if_complete():
        return {"status": "all documents processed and embeddings saved"}
    else:
        extraction.process_documents()
        embedding.embed_documents()
        return {"status": "documents processed and embeddings saved"}


@app.post("/ask")
def ask_question(req: QueryRequest):
    metadata_filter = {"topic": req.topic} if req.topic else None
    answer = session_manager.ask_question(
        session_id=req.session_id,
        query=req.query, 
        top_k=req.top_k, 
        metadata_filter=metadata_filter
    )
    return {
        "query": req.query,
        "answer": answer,
        "top_k": req.top_k,
        "metadata_filter": metadata_filter,
        "session_id": req.session_id 
    }

@app.post("/clear-session")
def clear_session(req: ClearRequest, authorization: str = Header(...)):
   
    verify_auth(authorization)

    result = session_manager.clear_session(req.session_id)
    return {"message": result, "session_id": req.session_id}

@app.post("/create-session")
def create_session(req: SessionRequest, authorization: str = Header(...)):

    verify_auth(authorization)

    session_manager.create_session(req.session_id)
    return {"message": f"Session {req.session_id} created", "session_id": req.session_id}

@app.get("/sessions")
def list_sessions(authorization: str = Header(...)):

    verify_auth(authorization)

    sessions = session_manager.list_sessions()
    return {"sessions": sessions, "total_sessions": len(sessions)}

@app.get("/session-history/{session_id}")
def get_session_history(session_id: str, authorization: str = Header(...)):

    verify_auth(authorization)
    
    history = session_manager.get_session_history(session_id)
    return {
        "session_id": session_id, 
        "history": history, 
        "message_count": len(history)
        }

@app.get("/")
def root():
    return {"message": "RAG PDF QA API is running"}

from openai import OpenAI
from search import search
import json
import os

client = OpenAI(api_key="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")

def detect_language(text):
    """Simple language detection"""
    if any(char in text for char in 'أبتثجحخدذرزسشصضطظعغفقكلمنهوي'):
        return "arabic"
    elif any(char in text for char in 'áéíóúñ¿¡'):
        return "spanish"
    elif any(char in text for char in 'àâæçéèêëîïôœùûÿ'):
        return "french"
    else:
        return "english"

def answer_question(query, top_k=5, metadata_filter=None, chat_history=None):
    
    if chat_history is None:
        chat_history = []

    top_chunks = search(query, top_k=top_k, metadata_filter=metadata_filter)
    if not top_chunks:
        return "No relevant documents found."

    context = ""
    for i, chunk in enumerate(top_chunks):
        context += f"--- SOURCE {i+1}: {chunk['filename']} ---\n{chunk['chunk_text']}\n\n"
    
    lang = detect_language(query)

    system_message = f"""
You are a helpful assistant. Use ONLY the context below to answer questions.

INSTRUCTIONS:
- Answer in {lang.upper()} language.
- Consider the conversation history when answering.
- Use only the provided context.

CONTEXT FROM DOCUMENTS:
{context}
"""
    
    messages = [
        {"role": "system", "content": system_message}
    ]
    
    for message in chat_history[-6:]:  
        messages.append(message)
    
    messages.append({"role": "user", "content": query})
    
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0
    )

    answer = completion.choices[0].message.content
    
    return answer


class SessionManager:
    def __init__(self, storage_file="session_history.json"):
        self.sessions = {}
        self.storage_file = storage_file
        self.load_sessions()  # Load existing sessions on startup
    
    def load_sessions(self):
        """Load all sessions from file"""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    self.sessions = json.load(f)
                print(f"Loaded {len(self.sessions)} sessions from {self.storage_file}")
            else:
                print("No existing session file found, starting fresh")
                self.sessions = {}
        except Exception as e:
            print(f"Error loading sessions: {e}")
            self.sessions = {}
    
    def save_sessions(self):
        """Save all sessions to file"""
        try:
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(self.sessions, f, ensure_ascii=False, indent=2)
            print(f"Saved {len(self.sessions)} sessions to {self.storage_file}")
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def save_session(self, session_id):
        """Save a specific session immediately"""
        try:
    
            self.save_sessions()
        except Exception as e:
            print(f"Error saving session {session_id}: {e}")
    
    def create_session(self, session_id):
        """Create a new session"""
        if session_id not in self.sessions:
            self.sessions[session_id] = []
            print(f"Created new session: {session_id}")
            self.save_session(session_id)
        return self.sessions[session_id]
    
    def get_session(self, session_id):
        """Get or create a session"""
        return self.create_session(session_id)
    
    def ask_question(self, session_id, query, top_k=5, metadata_filter=None):
        """Ask a question within a session"""
        chat_history = self.get_session(session_id)
        
        answer = answer_question(
            query=query,
            top_k=top_k, 
            metadata_filter=metadata_filter, 
            chat_history=chat_history
        )
        
        chat_history.append({"role": "user", "content": query})
        chat_history.append({"role": "assistant", "content": answer})
        
        if len(chat_history) > 10: 
            chat_history = chat_history[-10:]
            self.sessions[session_id] = chat_history
        
        self.save_session(session_id)
        
        return answer
    
    def clear_session(self, session_id):
        """Clear a specific session"""
        if session_id in self.sessions:
            self.sessions[session_id] = []
            self.save_session(session_id)
            return f"Session {session_id} cleared"
        return "Session not found"
    
    def get_session_history(self, session_id):
        """Get history for a session"""
        return self.sessions.get(session_id, [])
    
    def list_sessions(self):
        """List all active sessions"""
        return list(self.sessions.keys())
    
    def delete_session(self, session_id):
        """Delete a session completely"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self.save_sessions()
            return f"Session {session_id} deleted"
        return "Session not found"


session_manager = SessionManager("chat_sessions.json")

def ask_with_session(session_id, query, top_k=5, metadata_filter=None):
    """Simple wrapper for existing code"""
    return session_manager.ask_question(session_id, query, top_k, metadata_filter)
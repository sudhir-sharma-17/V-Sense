import os
import sys

# 🔥 CRITICAL: Fix for ModuleNotFoundError
# We add the root directory AND the backend directory to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(BASE_DIR)) # Root
sys.path.append(BASE_DIR) # services/backend

import re
import sqlite3
import asyncio
import json
import uvicorn
import yt_dlp
import ollama
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from youtube_transcript_api import YouTubeTranscriptApi

# Now it's safe to import local modules
from rag_manager import RAGManager

import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("v-sense-backend")

app = FastAPI(title="V-SENSE Backend - Visual Guru Pro")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DATABASE SETUP ---
DB_PATH = os.path.join(os.path.dirname(__file__), "v_sense.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  link TEXT, 
                  query TEXT, 
                  summary TEXT, 
                  timestamp DATETIME)''')
    c.execute('''CREATE TABLE IF NOT EXISTS chat_messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  history_id INTEGER,
                  role TEXT,
                  content TEXT,
                  timestamp DATETIME,
                  FOREIGN KEY(history_id) REFERENCES history(id))''')
    conn.commit()
    conn.close()

init_db()

# Initialize RAG
rag = RAGManager()

# --- MODELS ---
class ChatRequest(BaseModel):
    history_id: int
    message: str

# --- PROMPT ---
VISUAL_GURU_PROMPT = """You are the 'V-Sense Visual Guru'—the world's most advanced educational guide. 
Your goal is to transform transcript content into a high-fidelity, visual-first masterclass.

STRICT OUTPUT RULES:
1. **Language Affinity**: Detect the user's conversational language/style (e.g., Hinglish, Kannada, English). TEACH back in that same comfortable style.
2. **Hierarchical Markdown**: Use # for Title, ## for Chapter summaries, and ### for detailed nested points.
3. **Visual First**: 
   - ALWAYS include at least one `mermaid` diagram (flowchart or mindmap) explaining the core concept.
   - Use beautiful Markdown Tables for numerical data or comparisons.
4. **Citations & Ground Truth**: 
   - Base your response ONLY on the provided context chunks.
   - Cite sources in exactly this format: [Source N].
   - If information is missing, say: "My records are silent on this, brother."
5. **Data Extraction (HIDDEN JSON)**:
   - At the VERY END of your response, provide a JSON block delimited by `---JSON_DATA---`.
   - The JSON should strictly extract: {"entities": [], "key_dates": [], "core_concepts": []}

Structure your response to be premium, professional, and visually stunning."""

# --- ENDPOINTS ---

@app.get("/history")
async def get_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, link, query, summary, timestamp FROM history ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "link": r[1], "query": r[2], "summary": r[3], "time": r[4]} for r in rows]

@app.delete("/delete-item/{id}")
async def delete_item(id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM chat_messages WHERE history_id = ?", (id,))
    c.execute("DELETE FROM history WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return {"status": "success"}

@app.post("/analyze")
async def analyze(
    link: Optional[str] = Form(None),
    query: str = Form(...),
    file: Optional[UploadFile] = File(None)
):
    logger.info(f"🚀 Analyze request: {query} (Link: {link})")
    
    context = ""
    raw_transcript = ""
    
    # 1. Process Input
    if link:
        try:
            video_id = re.search(r'(?:v=|\/)([0-9A-Za-z_-]{11}).*', link).group(1)
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            raw_transcript = " ".join([t['text'] for t in transcript_list])
            # Index for RAG
            rag.index_text(raw_transcript, metadata={"source": link})
        except Exception as e:
            logger.error(f"Transcript error: {e}")
            raw_transcript = "No transcript available."

    # 2. RAG Retrieval
    relevant_chunks = rag.search(query, k=5)
    context = "\n".join([f"[Source {i+1}]: {c.get('text', '')}" for i, c in enumerate(relevant_chunks)])

    # 3. Model Logic
    ai_priority = os.getenv("AI_PRIORITY", "GEMINI")
    final_reply = ""

    if ai_priority == "GEMINI":
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        model = genai.GenerativeModel('gemini-2.0-flash', system_instruction=VISUAL_GURU_PROMPT)
        prompt = f"CONTEXT: {context}\n\nUSER QUESTION: {query}"
        response = model.generate_content(prompt)
        final_reply = response.text
    else:
        full_prompt = f"SYSTEM: {VISUAL_GURU_PROMPT}\n\nCONTEXT: {context}\n\nUSER QUESTION: {query}"
        response = ollama.chat(model=os.getenv("OLLAMA_MODEL", "llama3.2"), messages=[{'role': 'user', 'content': full_prompt}])
        final_reply = response['message']['content']

    # 4. Save & Return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO history (link, query, summary, timestamp) VALUES (?, ?, ?, ?)",
              (link, query, final_reply, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    h_id = c.lastrowid
    conn.commit()
    conn.close()

    return {"reply": final_reply, "history_id": h_id}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    # Retrieve content from previous session for context
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT summary FROM history WHERE id = ?", (request.history_id,))
    summary = c.fetchone()
    conn.close()

    relevant_chunks = rag.search(request.message, k=3)
    context = "\n".join([f"[Source {i+1}]: {c.get('text', '')}" for i, c in enumerate(relevant_chunks)])
    
    full_prompt = (
        f"CONTEXT FROM RETRIEVAL: {context}\n\n"
        f"PREVIOUS SUMMARY: {summary[0] if summary else ''}\n\n"
        f"USER FOLLOW-UP: {request.message}"
    )

    ai_priority = os.getenv("AI_PRIORITY", "GEMINI")
    if ai_priority == "GEMINI":
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        model = genai.GenerativeModel('gemini-2.0-flash', system_instruction=VISUAL_GURU_PROMPT)
        response = model.generate_content(full_prompt)
        final_reply = response.text
    else:
        response = ollama.chat(model=os.getenv("OLLAMA_MODEL", "llama3.2"), messages=[
            {'role': 'system', 'content': VISUAL_GURU_PROMPT},
            {'role': 'user', 'content': full_prompt}
        ])
        final_reply = response['message']['content']

    return {"content": final_reply}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
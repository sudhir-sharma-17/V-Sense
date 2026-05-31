import os
import httpx
import uvicorn
import logging
import json
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from tenacity import retry, stop_after_attempt, wait_exponential

from dotenv import load_dotenv
load_dotenv()

# Setup structured logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger("v-sense-gateway")

app = FastAPI(title="V-SENSE Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=json.loads(os.getenv("ALLOWED_ORIGINS", '["*"]')), 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    url: str

@app.get("/")
async def health():
    return {"status": "V-SENSE Gateway Online"}

# --- THE ANALYSIS ROUTE ---
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def forward_to_worker(url: str):
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, json={"url": request_url_placeholder}) # Wait, I need to pass the url properly
        return response

# Refactoring the route to use the retry helper
@app.post("/analyze")
async def analyze_video(request: VideoRequest):
    worker_url = os.getenv("WORKER_ML_URL", "http://localhost:8001/analyze")
    logger.info(f"🚀 UI requested analysis for: {request.url}")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def call_worker():
        async with httpx.AsyncClient(timeout=120.0) as client:
            return await client.post(worker_url, json={"url": request.url})

    try:
        response = await call_worker()
        logger.info(f"🛰️ Worker responded with status: {response.status_code}")
        
        if response.status_code == 404:
            return {"analysis": ">>> ERROR: Worker-ML says this route doesn't exist (404)."}
            
        return response.json()
            
    except Exception as e:
        logger.error(f"❌ Gateway Error (after retries): {str(e)}")
        return {"analysis": f">>> SYSTEM_ERROR: {str(e)}"}

# --- THE QUERY ROUTE (For doubts) ---
@app.post("/query")
async def ask_doubt(request: Request):
    try:
        data = await request.json()
        user_prompt = data.get("prompt")
        logger.info(f"❓ User asked: {user_prompt}")
        return {"answer": f"V-SENSE received your question: '{user_prompt}'. RAG integration coming next!"}
    except Exception as e:
        return {"answer": f"Error: {str(e)}"}

@app.get("/history")
async def get_history():
    return {
        "results": [
            {"video_name": "Latest Analysis", "summary": "System ready for first video."}
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
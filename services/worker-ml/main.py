import cv2
import yt_dlp
from google import genai  # <--- Use the 2026 Stable SDK
from google.genai import types
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import time
from PIL import Image
import logging
import uvicorn
import numpy as np
import ollama
import json
import asyncio
from io import BytesIO

# 1. Logging Setup
from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger("v-sense-worker")

app = FastAPI(title="V-SENSE ML Worker")

app.add_middleware(
    CORSMiddleware,
    allow_origins=json.loads(os.getenv("ALLOWED_ORIGINS", '["*"]')),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Gemini Configuration (Updated for 2026 Stable Release)
# 2. Gemini Configuration
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    logger.error("❌ CRITICAL: GOOGLE_API_KEY missing!")
    client = None
else:
    # Initialize the NEW client
    client = genai.Client(api_key=api_key)
    # Define the ID as a string
    MODEL_ID = "gemini-2.0-flash" 
    logger.info(f"✅ Gemini API Configured: {MODEL_ID}")


class AnalyzeRequest(BaseModel):
    url: str

# --- CORE UTILITIES ---

def extract_frames(url, max_frames=10, interval_sec=2):
    logger.info(f"🎞️ Starting extraction: {url}")
    ydl_opts = {
        'format': 'best[height<=360]', 
        'quiet': True,
        'no_warnings': True,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    frames = []
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            stream_url = info.get('url')
            
        cap = cv2.VideoCapture(stream_url)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        frame_interval = int(fps * interval_sec)
        
        current_frame = 0
        while len(frames) < max_frames:
            ret, frame = cap.read()
            if not ret: break
                
            if current_frame % frame_interval == 0:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                img.thumbnail((512, 512))
                frames.append(img)
                logger.info(f"📸 Captured frame {len(frames)}")
            current_frame += 1
        cap.release()
    except Exception as e:
        logger.error(f"❌ Extraction Error: {str(e)}")
    return frames

# --- ROUTES ---

@app.post("/analyze")
async def analyze_video(request: AnalyzeRequest):
    logger.info(f"📥 Received Analysis Request: {request.url}")
    
    frames = extract_frames(request.url)
    if not frames:
        raise HTTPException(status_code=400, detail="Could not extract frames.")

    ai_priority = os.getenv("AI_PRIORITY", "GEMINI").upper()
    vision_model = os.getenv("OLLAMA_VISION_MODEL", "llava")

    prompt = (
        "You are V-SENSE VISUAL ANALYST. 🎓\n"
        "Analyze these sequential video frames with DEPTH and HIERARCHY:\n"
        "# 🎬 Scene Report\n"
        "## 👁️ Overview\n"
        "Provide a high-level summary of the events.\n"
        "## 📽️ Detailed Breakdown\n"
        "- Major Action\n"
        "  - Specific Detail 1\n"
        "  - Specific Detail 2\n"
        "## 🛡️ Technical Status\n"
        "**Status**: CAUTION | ALERT | SECURE"
    )

    async def try_ollama_vision():
        try:
            logger.info(f"🏠 V-SENSE: Trying Local Vision ({vision_model})...")
            # Convert PIL frames to bytes for Ollama
            image_bytes = []
            for img in frames:
                buf = BytesIO()
                img.save(buf, format='JPEG')
                image_bytes.append(buf.getvalue())

            response = ollama.chat(
                model=vision_model,
                messages=[{
                    'role': 'user',
                    'content': prompt,
                    'images': image_bytes
                }]
            )
            return "🏠 [LOCAL AI MODE] " + response['message']['content']
        except Exception as e:
            logger.error(f"🚨 Local Vision Error: {e}")
            return None

    async def try_gemini_vision():
        if not client:
            logger.error("❌ Gemini Client not configured.")
            return None
        try:
            logger.info("🧠 V-SENSE: Trying Gemini Vision...")
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt] + frames
            )
            return response.text
        except Exception as e:
            logger.error(f"❌ Gemini Vision Failed: {e}")
            return None

    # --- EXECUTION BASED ON PRIORITY ---
    analysis_result = None

    if ai_priority == "OLLAMA":
        analysis_result = await try_ollama_vision()
        if not analysis_result:
            analysis_result = await try_gemini_vision()
    else:
        analysis_result = await try_gemini_vision()
        if not analysis_result:
            analysis_result = await try_ollama_vision()

    if analysis_result:
        logger.info("✅ Analysis successful")
        return {"analysis": analysis_result}
    
    raise HTTPException(status_code=500, detail="Both Cloud and Local Vision workers failed.")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
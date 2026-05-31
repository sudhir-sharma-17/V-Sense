#!/bin/bash
set -e

echo "🧹 Cleaning up old environment..."
rm -rf .venv

echo "🚀 Setting up V-SENSE AI Local Environment..."

# 1. Python Venv Setup
echo "📦 Creating fresh Python virtual environment..."
python3 -m venv .venv

echo "🐍 Installing Core Python dependencies..."
./.venv/bin/python3 -m pip install --upgrade pip
./.venv/bin/python3 -m pip install python-dotenv yt-dlp opencv-python-headless pillow fastapi uvicorn python-multipart google-genai httpx numpy ollama youtube_transcript_api tenacity sqlalchemy

# Catch-all for any other requirements
./.venv/bin/python3 -m pip install -r unified_requirements.txt

# Optional: psycopg2-binary can fail on some Macs without Postgres headers
echo "🗄️ Attempting to install Postgres support (optional)..."
./.venv/bin/python3 -m pip install psycopg2-binary || echo "⚠️ Postgres support skipped (not needed for local SQLite mode)."

# 2. Frontend Dependencies
echo "⚛️ Installing Frontend dependencies..."
(cd services/frontend && npm install)

echo "✅ Setup complete! run './run_all.sh' to start the services."

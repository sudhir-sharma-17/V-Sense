#!/bin/bash

# Terminate all background processes on Ctrl+C
trap 'kill %1 %2 %3 %4 2>/dev/null' SIGINT

echo "🧹 Cleaning up old processes and locks..."
# Aggressively kill anything on our ports
for port in 8000 8001 8080 3000; do
    lsof -ti:$port | xargs kill -9 2>/dev/null || true
done

# Remove Next.js development lock if it exists
rm -rf services/frontend/.next/dev/lock 2>/dev/null || true

sleep 1

echo "🚀 Starting V-SENSE AI Platform locally..."

# Check for venv
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found! Run ./setup_local.sh first."
    exit 1
fi

# 1. Start Worker-ML (Port 8001)
echo "🛰️ Starting Worker-ML..."
./.venv/bin/python3 -m uvicorn services.worker-ml.main:app --host 0.0.0.0 --port 8001 --reload &
sleep 2

# 2. Start Gateway (Port 8080)
echo "🛡️ Starting Gateway..."
./.venv/bin/python3 -m uvicorn services.gateway.src.main:app --host 0.0.0.0 --port 8080 --reload &
sleep 2

# 3. Start Backend (Port 8000)
echo "🧠 Starting Backend..."
# Add current directory to PYTHONPATH for local imports
PYTHONPATH=$PYTHONPATH:$(pwd)/services/backend ./.venv/bin/python3 -m uvicorn services.backend.main:app --host 0.0.0.0 --port 8000 --reload &
sleep 2

# 4. Start Frontend (Port 3000)
echo "⚛️ Starting Frontend..."
cd services/frontend && npm run dev &
sleep 2

echo "✅ All services started! Access at http://localhost:3000"

# Wait for all background processes
wait

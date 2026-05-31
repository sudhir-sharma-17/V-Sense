# V-SENSE AI: Local Execution Guide

You can now run the entire V-SENSE AI platform directly on your Mac without Docker Desktop.

## Prerequisites

### 1. Qdrant (Vector Database)
To run Qdrant locally without Docker:
- **Using Homebrew**: 
  ```bash
  brew tap qdrant/tap
  brew install qdrant
  brew services start qdrant
  ```
- **Manual Binary**: Download from the [Qdrant GitHub Releases](https://github.com/qdrant/qdrant/releases/latest) and run it.
Default port: `6333`

### 2. Ollama (Local AI Fallback)
The backend uses Ollama if the cloud Gemini API is busy.
- Download from [ollama.com](https://ollama.com).
- **Required Models**:
  - `ollama pull llama3.2` (For general analysis/chat)
  - `ollama pull llava` (For visual frame analysis)

---

## AI Priority Selection

You can now toggle between **Local-First** and **Cloud-First** modes in your `.env` file:

```bash
# To run entirely locally (No API costs, max privacy)
AI_PRIORITY=OLLAMA

# To use Gemini High-Performance Cloud
AI_PRIORITY=GEMINI
```

### Step 1: Initial Setup
Run the setup script only once to install all dependencies for Python and the Frontend.
```bash
chmod +x setup_local.sh
./setup_local.sh
```

### Step 2: Run the Platform
This single script will start the **ML-Worker**, **Gateway**, **Backend**, and **Frontend** concurrently.
```bash
chmod +x run_all.sh
./run_all.sh
```

---

## Service Mapping Checklist
- **Frontend**: `http://localhost:3000`
- **Backend**: `http://localhost:8000`
- **Gateway**: `http://localhost:8080` (Proxies to Worker-ML)
- **Worker-ML**: `http://localhost:8001`
- **Qdrant**: `http://localhost:6333`

## Troubleshooting
- **Port Conflicts**: Ensure no other services are running on 3000, 8000, 8080, or 8001.
- **Python Version**: This project requires Python 3.9+.
- **Virtual Environment**: The scripts handle venv activation automatically.

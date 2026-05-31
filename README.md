# 🎓 V-SENSE: Visual Guru Pro

> **Transforming the world's knowledge into high-fidelity visual masterclasses.**

V-SENSE is an advanced AI-powered educational platform designed to bridge the gap between complex audio-visual content and structured, visual-first learning. By leveraging multi-modal LLMs and RAG (Retrieval-Augmented Generation), V-SENSE extracts, analyzes, and re-teaches content with unprecedented depth and clarity.

![V-SENSE Architecture](https://img.shields.io/badge/Architecture-Microservices-blue?style=for-the-badge)
![Next.js](https://img.shields.io/badge/Next.js-16-black?style=for-the-badge&logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688?style=for-the-badge&logo=fastapi)
![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google-gemini)

---

## 🌟 Key Features

### 🎬 Scene-by-Scene Visual Analysis
Specialized ML workers capture real-time frames from video streams and analyze them using vision-capable LLMs (Gemini/Llava), providing a deep breakdown of visual events.

### 📊 Visual-First Learning
Automatically generates **Mermaid Diagrams** (flowcharts, mindmaps) and beautiful **Markdown Tables** to synthesize complex data into digestible visual formats.

### 🔍 RAG-Powered Intelligence
Deep-search within dense transcripts using **Qdrant** vector storage. Ask complicated questions and get source-cited answers from the specific context of the video.

### 🌍 Multi-lingual Affinity
V-SENSE detects your conversational style—be it English, Kannada, or Hinglish—and teaches you back in the language you're most comfortable with.

### 💬 Persistent Educational Chat
Interactive follow-up sessions allow you to dive deeper into specific chapters, ensuring complete mastery of the subject.

---

## 🏗️ Technical Architecture

V-SENSE is built on a resilient, 4-tier microservices architecture:

1.  **Frontend (Next.js 16)**: A premium, glassmorphic dashboard for interactive analysis and learning.
2.  **Gateway (FastAPI)**: The resilient entry point that manages request routing and worker retries.
3.  **Backend (FastAPI)**: The core engine handling transcript extraction, RAG management, and LLM orchestration.
4.  **Worker-ML (FastAPI/OpenCV)**: Specialized vision microservice for frame extraction and multi-modal analysis.

```mermaid
graph TD
    UI[Frontend - Next.js] --> GW[Gateway]
    GW --> BE[Backend]
    GW --> ML[Worker ML]
    BE --> QDR[Qdrant Vector DB]
    BE --> SL[SQLite / Postgres]
    ML --> CV[OpenCV Frame Extraction]
    ML --> GM[Gemini / Ollama Vision]
```

---

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose
- Google API Key (for Gemini 2.5)
- Ollama (optional, for local inference)

### Fast Launch (Docker)
1. Clone the repository.
2. Create a `.env` file based on `.env.example`.
3. Run the orchestration script:
   ```bash
   bash run_all.sh
   ```
   *Or use Docker Compose directly:*
   ```bash
   docker-compose up --build
   ```

### Manual Development Setup
Each service can be run independently using Python 3.10+ or Node 18+. Refer to the `setup_local.sh` script for automated environment configuration.

---

## 🛠️ Tech Stack

- **Linguistic Logic**: Gemini 2.0 Flash, Llama 3.2
- **Vision Intelligence**: Gemini 2.5 Flash, Llava
- **Vector Storage**: Qdrant
- **Data Persistence**: PostgreSQL, SQLite
- **Backend Framework**: FastAPI (v0.100+)
- **Frontend Framework**: Next.js 16 (React 19)
- **Visuals**: Mermaid.js, Tailwind CSS

---

## 📜 Source & Citations
V-SENSE prioritizes **Ground Truth**. All generated content includes citations `[Source N]` to ensure the AI remains anchored to the original context provided in the transcripts.

---

Developed with ❤️ by [Prajwal-ishwar-naik](https://github.com/Prajwal-ishwar-naik)

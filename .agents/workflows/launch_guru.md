---
description: V-Sense "Visual Guru" Setup & Launch
---
// turbo-all
### 🚀 V-Sense Visual Guru Launch Sequence

Follow these steps to initialize the new RAG (Retrieval) engine and the Visual Guru persona.

1. **Pull the Local Embedding Model (Ollama)**
   - Requirement: Ensure Ollama is running in the background.
   ```bash
   ollama pull nomic-embed-text
   ```

2. **Clean & Reinstall Dependencies**
   - This ensures `qdrant-client` and `react-markdown` are properly linked.
   - Command: `chmod +x setup_local.sh && ./setup_local.sh`

3. **Configure Environment**
   - Open `.env` and ensure `GOOGLE_API_KEY` is present.
   - (Optional) Set `AI_PRIORITY=GEMINI` for faster cloud analysis or `AI_PRIORITY=OLLAMA` for 100% private analysis.

4. **Start the Platform**
   ```bash
   chmod +x run_all.sh
   ./run_all.sh
   ```

5. **Verify the "Guru" Persona**
   - Wait for the frontend to load at `http://localhost:3000`.
   - Paste a YouTube link or upload a file.
   - Observe the structured output (Headings, Sub-points, potentially Tables).
   - Open the chat and ask: "Can you explain the main points using a table?"

---
*Created by Antigravity AI for the V-Sense Platform.* 🎓🚀📽️

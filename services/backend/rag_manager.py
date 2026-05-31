import os
import uuid
import ollama
import logging
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct

logger = logging.getLogger("v-sense-rag")

# --- 1. CONFIGURATION ---
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
COLLECTION_NAME = "vsense_vectors"
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# Ensure collection exists
def init_qdrant():
    try:
        collections = client.get_collections().collections
        exists = any(c.name == COLLECTION_NAME for c in collections)
        if not exists:
            logger.info(f"🆕 Creating Qdrant collection: {COLLECTION_NAME}")
            client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=768, distance=Distance.COSINE),
            )
    except Exception as e:
        logger.error(f"❌ Qdrant Connection Error: {e}")

# --- 2. THE RAG ENGINE ---

class RAGManager:
    @staticmethod
    def chunk_text(text, size=600, overlap=100):
        """Splits transcript into manageable chunks for semantic search."""
        chunks = []
        for i in range(0, len(text), size - overlap):
            chunks.append(text[i : i + size])
        return chunks

    @staticmethod
    async def index_transcript(history_id: int, transcript: str):
        """Chunks, embeds, and stores transcript in Qdrant."""
        init_qdrant()
        chunks = RAGManager.chunk_text(transcript)
        
        points = []
        for i, chunk in enumerate(chunks):
            try:
                # Generate embedding via Ollama
                response = ollama.embeddings(model=EMBED_MODEL, prompt=chunk)
                embedding = response["embedding"]
                
                points.append(PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        "history_id": history_id,
                        "text": chunk,
                        "chunk_index": i
                    }
                ))
            except Exception as e:
                logger.error(f"⚠️ Indexing Chunk {i} failed: {e}")
                continue
        
        if points:
            client.upsert(collection_name=COLLECTION_NAME, points=points)
            logger.info(f"✅ Indexed {len(points)} chunks for History ID: {history_id}")

    @staticmethod
    async def retrieve_context(history_id: int, query: str, limit=5):
        """Searches Qdrant for the most relevant transcript segments."""
        try:
            # Embed the query
            response = ollama.embeddings(model=EMBED_MODEL, prompt=query)
            query_vector = response["embedding"]
            
            # Search with Filter (only for this video's history_id)
            search_result = client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_vector,
                query_filter={
                    "must": [
                        {"key": "history_id", "match": {"value": history_id}}
                    ]
                },
                limit=limit
            )
            
            context = "\n---\n".join([res.payload["text"] for res in search_result])
            return context if context else "No specific snippets found."
        except Exception as e:
            logger.error(f"❌ Retrieval failed: {e}")
            return "Error retrieving detailed snippets."

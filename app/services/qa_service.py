import hashlib
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from app.core import get_logger

logger = get_logger(__name__)

# Load embedding model for Arabic
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
embedding_model: Optional[SentenceTransformer] = None
CHUNK_SIZE = 256
CHUNK_OVERLAP = 64
SIMILARITY_THRESHOLD = 0.5
TOP_K = 5


def load_embedding_model() -> SentenceTransformer:
    global embedding_model
    if embedding_model is None:
        logger.info("Loading embedding model")
        embedding_model = SentenceTransformer(EMBEDDING_MODEL)
    return embedding_model


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP) -> List[Dict[str, Any]]:
    """Split text into overlapping chunks with metadata"""
    chunks = []
    words = text.split()
    
    for i in range(0, len(words), chunk_size - chunk_overlap):
        chunk_words = words[i:i + chunk_size]
        chunk_text = " ".join(chunk_words)
        
        chunk_metadata = {
            "chunk_id": hashlib.md5(chunk_text.encode()).hexdigest(),
            "start_index": i,
            "end_index": i + len(chunk_words),
            "word_count": len(chunk_words)
        }
        
        chunks.append({
            "text": chunk_text,
            "metadata": chunk_metadata
        })
    
    return chunks


def embed_texts(texts: List[str]) -> np.ndarray:
    """Embed list of texts using sentence-transformers"""
    model = load_embedding_model()
    return model.encode(texts, convert_to_numpy=True)


def get_top_k_chunks(
    query: str,
    chunks: List[Dict[str, Any]],
    top_k: int = TOP_K,
    threshold: float = SIMILARITY_THRESHOLD
) -> List[Dict[str, Any]]:
    """Retrieve top-k most similar chunks using cosine similarity"""
    chunk_texts = [chunk["text"] for chunk in chunks]
    
    # Embed query and chunks
    query_embedding = embed_texts([query])
    chunk_embeddings = embed_texts(chunk_texts)
    
    # Calculate cosine similarities
    similarities = cosine_similarity(query_embedding, chunk_embeddings)[0]
    
    # Filter by threshold and rank
    results = []
    for idx, (chunk, sim) in enumerate(zip(chunks, similarities)):
        if sim >= threshold:
            results.append({
                **chunk,
                "similarity_score": float(sim)
            })
    
    # Sort by score descending and take top k
    results.sort(key=lambda x: x["similarity_score"], reverse=True)
    return results[:top_k]


def prepare_context(chunks: List[Dict[str, Any]]) -> str:
    """Combine top chunks into a single context"""
    return "\n\n".join([chunk["text"] for chunk in chunks])

from typing import Dict, Any, List
from app.ml.models import (
    load_classification_model,
    load_qa_model
)
from app.core.logger import get_logger
from app.services.qa_service import chunk_text, get_top_k_chunks, prepare_context

logger = get_logger(__name__)


def classify_text(text: str) -> Dict[str, Any]:
    pipeline = load_classification_model()
    results = pipeline(text)[0]
    
    scores = {res["label"]: res["score"] for res in results}
    max_score_label = max(results, key=lambda x: x["score"])
    
    return {
        "label": max_score_label["label"],
        "confidence": max_score_label["score"],
        "scores": scores
    }


def detect_dialect(text: str) -> Dict[str, Any]:
    msa_confidence = 0.6 + 0.2 * (len(text) % 5) / 4
    egyptian_confidence = 1 - msa_confidence
    
    if msa_confidence > egyptian_confidence:
        detected = "MSA"
        conf = msa_confidence
    else:
        detected = "Egyptian"
        conf = egyptian_confidence
    
    return {
        "detected_dialect": detected,
        "confidence": conf,
        "scores": {
            "MSA": msa_confidence,
            "Egyptian": egyptian_confidence
        }
    }


def answer_question(question: str, context: str) -> Dict[str, Any]:
    pipeline = load_qa_model()
    
    # Step 1: Chunk the context
    chunks = chunk_text(context)
    logger.info(f"Split context into {len(chunks)} chunks")
    
    # Step 2: Retrieve top-k chunks
    retrieved_chunks = get_top_k_chunks(question, chunks)
    logger.info(f"Retrieved {len(retrieved_chunks)} relevant chunks")
    
    # Step 3: Prepare combined context
    combined_context = prepare_context(retrieved_chunks) if retrieved_chunks else context
    
    # Step 4: Get answer from QA model
    result = pipeline(question=question, context=combined_context)
    
    # Step 5: Format return with retrieved chunks
    return {
        "answer": result["answer"],
        "confidence": result["score"],
        "start_index": result["start"],
        "end_index": result["end"],
        "retrieved_chunks": retrieved_chunks
    }

from fastapi import APIRouter, HTTPException, Depends
from app.schemas import TextInput, ClassificationResult
from app.ml import classify_text
from app.core import get_logger, get_current_user
from app.utils import get_cached_result, set_cached_result
import time

router = APIRouter()
logger = get_logger(__name__)


@router.post("", response_model=ClassificationResult)
async def classify(text_input: TextInput, current_user = Depends(get_current_user)):
    start_time = time.time()
    try:
        logger.info("Classifying text", text_length=len(text_input.text))
        
        cached_result = get_cached_result("classification", text_input.text)
        if cached_result is not None:
            logger.info("Returning cached classification result")
            latency = time.time() - start_time
            return ClassificationResult(**cached_result)
        
        result = classify_text(text_input.text)
        set_cached_result("classification", text_input.text, result)
        
        latency = time.time() - start_time
        logger.info(
            "Text classified successfully",
            label=result["label"],
            confidence=result["confidence"],
            latency_seconds=latency
        )
        return ClassificationResult(**result)
    except Exception as e:
        logger.error("Classification failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to classify text")

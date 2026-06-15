from fastapi import APIRouter, HTTPException, Depends
from app.schemas import TextInput, DialectResult
from app.ml import detect_dialect
from app.core import get_logger, get_current_user
from app.utils import get_cached_result, set_cached_result
import time

router = APIRouter()
logger = get_logger(__name__)


@router.post("", response_model=DialectResult)
async def detect(text_input: TextInput, current_user = Depends(get_current_user)):
    start_time = time.time()
    try:
        logger.info("Detecting dialect", text_length=len(text_input.text))
        
        cached_result = get_cached_result("dialect", text_input.text)
        if cached_result is not None:
            logger.info("Returning cached dialect detection result")
            latency = time.time() - start_time
            return DialectResult(**cached_result)
        
        result = detect_dialect(text_input.text)
        set_cached_result("dialect", text_input.text, result)
        
        latency = time.time() - start_time
        logger.info(
            "Dialect detected successfully",
            dialect=result["detected_dialect"],
            confidence=result["confidence"],
            latency_seconds=latency
        )
        return DialectResult(**result)
    except Exception as e:
        logger.error("Dialect detection failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to detect dialect")

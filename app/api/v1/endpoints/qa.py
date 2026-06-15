from fastapi import APIRouter, HTTPException, Depends
from app.schemas import QAInput, QAResult
from app.ml import answer_question
from app.core import get_logger, get_current_user
import time

router = APIRouter()
logger = get_logger(__name__)


@router.post("", response_model=QAResult)
async def answer(qa_input: QAInput, current_user = Depends(get_current_user)):
    start_time = time.time()
    try:
        logger.info(
            "Answering question",
            question_length=len(qa_input.question),
            context_length=len(qa_input.context)
        )
        result = answer_question(qa_input.question, qa_input.context)
        latency = time.time() - start_time
        logger.info(
            "Question answered successfully",
            answer=result["answer"],
            confidence=result["confidence"],
            latency_seconds=latency
        )
        return QAResult(**result)
    except Exception as e:
        logger.error("QA failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to answer question")

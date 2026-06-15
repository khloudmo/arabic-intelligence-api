from pydantic import BaseModel, Field
from typing import List, Dict, Any


class TextInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Arabic text to process")


class ClassificationResult(BaseModel):
    label: str
    confidence: float
    scores: Dict[str, float]


class DialectResult(BaseModel):
    detected_dialect: str
    confidence: float
    scores: Dict[str, float]


class QAInput(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description="Arabic question")
    context: str = Field(..., min_length=1, max_length=10000, description="Context text to answer from")


class ChunkMetadata(BaseModel):
    chunk_id: str
    start_index: int
    end_index: int
    word_count: int


class RetrievedChunk(BaseModel):
    text: str
    metadata: ChunkMetadata
    similarity_score: float


class QAResult(BaseModel):
    answer: str
    confidence: float
    start_index: int
    end_index: int
    retrieved_chunks: List[RetrievedChunk]

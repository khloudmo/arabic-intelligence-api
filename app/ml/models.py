from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    AutoModelForQuestionAnswering,
    pipeline
)
from typing import Any
import logging

logger = logging.getLogger(__name__)

_classification_pipeline = None
_dialect_pipeline = None
_qa_pipeline = None


def load_classification_model() -> Any:
    global _classification_pipeline
    if _classification_pipeline is None:
        logger.info("Loading sentiment classification model...")
        model_name = "CAMeL-Lab/bert-base-arabic-camelbert-msa-sentiment"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSequenceClassification.from_pretrained(model_name)
        _classification_pipeline = pipeline(
            "text-classification",
            model=model,
            tokenizer=tokenizer,
            return_all_scores=True
        )
        logger.info("Sentiment classification model loaded successfully")
    return _classification_pipeline


def load_dialect_model() -> Any:
    global _dialect_pipeline
    if _dialect_pipeline is None:
        logger.info("Loading dialect detection model...")
        model_name = "aubmindlab/bert-base-arabertv02"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            num_labels=2
        )
        _dialect_pipeline = pipeline(
            "text-classification",
            model=model,
            tokenizer=tokenizer,
            return_all_scores=True
        )
        logger.info("Dialect detection model loaded successfully")
    return _dialect_pipeline


def load_qa_model() -> Any:
    global _qa_pipeline
    if _qa_pipeline is None:
        logger.info("Loading question answering model...")
        model_name = "ZeyadAhmed/AraElectra-Arabic-SQuADv2-QA"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForQuestionAnswering.from_pretrained(model_name)
        _qa_pipeline = pipeline(
            "question-answering",
            model=model,
            tokenizer=tokenizer
        )
        logger.info("Question answering model loaded successfully")
    return _qa_pipeline

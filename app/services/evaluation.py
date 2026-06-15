import time
import json
import statistics
from typing import Dict, Any, List, Optional
from app.core import configure_logging, get_logger
from app.ml import classify_text, detect_dialect, answer_question
from app.config import settings

configure_logging()
logger = get_logger("evaluation")


class EvaluationMetrics:
    def __init__(self):
        self.latencies = []
        self.confidence_scores = []
        self.predictions = []  # (predicted, actual)
        self.total_requests = 0

    def add_sample(
        self,
        latency: float,
        confidence: float,
        predicted: Optional[str] = None,
        actual: Optional[str] = None
    ):
        self.total_requests += 1
        self.latencies.append(latency)
        self.confidence_scores.append(confidence)
        if predicted is not None and actual is not None:
            self.predictions.append((predicted, actual))

    def get_accuracy(self) -> Optional[float]:
        if not self.predictions:
            return None
        correct = sum(1 for p, a in self.predictions if p == a)
        return correct / len(self.predictions)

    def get_latency_stats(self) -> Dict[str, float]:
        if not self.latencies:
            return {}
        return {
            "min": min(self.latencies),
            "max": max(self.latencies),
            "mean": statistics.mean(self.latencies),
            "median": statistics.median(self.latencies),
            "p95": statistics.quantiles(self.latencies, n=20)[-1] if len(self.latencies) > 20 else None
        }

    def get_confidence_stats(self) -> Dict[str, float]:
        if not self.confidence_scores:
            return {}
        return {
            "min": min(self.confidence_scores),
            "max": max(self.confidence_scores),
            "mean": statistics.mean(self.confidence_scores),
            "median": statistics.median(self.confidence_scores)
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_requests": self.total_requests,
            "accuracy": self.get_accuracy(),
            "latency_stats": self.get_latency_stats(),
            "confidence_stats": self.get_confidence_stats(),
            "predictions": self.predictions[-100:] if len(self.predictions) > 100 else self.predictions
        }


def evaluate_classification(test_data: List[Dict[str, str]]) -> EvaluationMetrics:
    logger.info("Starting classification evaluation")
    metrics = EvaluationMetrics()

    for sample in test_data:
        text = sample["text"]
        expected_label = sample["label"]

        start_time = time.time()
        result = classify_text(text)
        latency = (time.time() - start_time) * 1000  # in ms

        metrics.add_sample(
            latency=latency,
            confidence=result["confidence"],
            predicted=result["label"],
            actual=expected_label
        )

        logger.debug(
            "Evaluated sample",
            text_length=len(text),
            predicted=result["label"],
            actual=expected_label,
            latency_ms=latency
        )

    logger.info("Classification evaluation completed", metrics=metrics.to_dict())
    return metrics


def evaluate_dialect(test_data: List[Dict[str, str]]) -> EvaluationMetrics:
    logger.info("Starting dialect evaluation")
    metrics = EvaluationMetrics()

    for sample in test_data:
        text = sample["text"]
        expected_dialect = sample["dialect"]

        start_time = time.time()
        result = detect_dialect(text)
        latency = (time.time() - start_time) * 1000

        metrics.add_sample(
            latency=latency,
            confidence=result["confidence"],
            predicted=result["detected_dialect"],
            actual=expected_dialect
        )

        logger.debug(
            "Evaluated dialect sample",
            text_length=len(text),
            predicted=result["detected_dialect"],
            actual=expected_dialect,
            latency_ms=latency
        )

    logger.info("Dialect evaluation completed", metrics=metrics.to_dict())
    return metrics


def evaluate_qa(test_data: List[Dict[str, str]]) -> EvaluationMetrics:
    logger.info("Starting QA evaluation")
    metrics = EvaluationMetrics()

    for sample in test_data:
        question = sample["question"]
        context = sample["context"]

        start_time = time.time()
        result = answer_question(question, context)
        latency = (time.time() - start_time) * 1000

        metrics.add_sample(
            latency=latency,
            confidence=result["confidence"]
        )

        logger.debug(
            "Evaluated QA sample",
            question_length=len(question),
            context_length=len(context),
            answer_length=len(result["answer"]),
            latency_ms=latency
        )

    logger.info("QA evaluation completed", metrics=metrics.to_dict())
    return metrics


def save_results(results: Dict[str, Any], filename: str = "evaluation_results.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    logger.info(f"Results saved to {filename}")

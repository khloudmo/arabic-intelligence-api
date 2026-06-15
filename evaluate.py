#!/usr/bin/env python3
"""
Evaluation script for Arabic NLP API models.
"""

from app.services.evaluation import (
    evaluate_classification,
    evaluate_dialect,
    evaluate_qa,
    save_results
)
from app.core import get_logger

logger = get_logger("evaluation_script")

# Test data
CLASSIFICATION_TEST_DATA = [
    {"text": "أحب هذا المنتج، هو رائع!", "label": "positive"},
    {"text": "هذا الفيلم كان سيئًا جدًا.", "label": "negative"},
    {"text": "الطعام في المطعم مقبول.", "label": "neutral"},
    {"text": "الخدمة سريعة وممتعة.", "label": "positive"},
    {"text": "لم يعجبني هذا الكتاب أبدًا.", "label": "negative"}
]

DIALECT_TEST_DATA = [
    {"text": "أنا ذاهب إلى المدرسة الآن.", "dialect": "MSA"},
    {"text": "ازيك يا باشا؟", "dialect": "Egyptian"},
    {"text": "كيف حالك اليوم؟", "dialect": "MSA"},
    {"text": "إيه الحال؟", "dialect": "Egyptian"},
    {"text": "شكرًا جزيلًا لك.", "dialect": "MSA"}
]

QA_TEST_DATA = [
    {
        "question": "ما عاصمة مصر؟",
        "context": "الجمهورية العربية المتحدة مصر، وعاصمتها القاهرة، هي دولة في شمال إفريقيا."
    },
    {
        "question": "ما هي اللغة الرسمية في مصر؟",
        "context": "اللغة العربية هي اللغة الرسمية في مصر."
    },
    {
        "question": "ما العملة المصرية؟",
        "context": "الجنيه المصري هو العملة الرسمية لمصر."
    }
]


def main():
    logger.info("Starting full evaluation of NLP models")
    results = {}

    # Evaluate classification
    if CLASSIFICATION_TEST_DATA:
        classification_metrics = evaluate_classification(CLASSIFICATION_TEST_DATA)
        results["classification"] = classification_metrics.to_dict()

    # Evaluate dialect detection
    if DIALECT_TEST_DATA:
        dialect_metrics = evaluate_dialect(DIALECT_TEST_DATA)
        results["dialect"] = dialect_metrics.to_dict()

    # Evaluate QA
    if QA_TEST_DATA:
        qa_metrics = evaluate_qa(QA_TEST_DATA)
        results["qa"] = qa_metrics.to_dict()

    # Save results
    save_results(results)
    logger.info("Evaluation finished successfully!")


if __name__ == "__main__":
    main()

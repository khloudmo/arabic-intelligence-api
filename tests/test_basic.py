def test_imports():
    from app.config import settings
    from app.core import configure_logging, get_logger
    from app.schemas import TextInput, ClassificationResult
    assert settings.project_name == "Arabic Intelligence API"


def test_chunking():
    from app.services.qa_service import chunk_text
    test_text = "هذا نص اختبار طويل للتأكد من أن تقسيم النص إلى أجزاء يعمل بشكل صحيح." * 10
    chunks = chunk_text(test_text)
    assert len(chunks) > 0
    assert all("text" in chunk and "metadata" in chunk for chunk in chunks)

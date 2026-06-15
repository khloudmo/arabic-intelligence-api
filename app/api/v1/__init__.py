from fastapi import APIRouter
from app.config import settings
from app.api.v1.endpoints import classification, dialect, qa, auth

api_v1_router = APIRouter(prefix=settings.api_v1_prefix)

api_v1_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_v1_router.include_router(classification.router, prefix="/classify", tags=["classification"])
api_v1_router.include_router(dialect.router, prefix="/dialect", tags=["dialect"])
api_v1_router.include_router(qa.router, prefix="/qa", tags=["qa"])

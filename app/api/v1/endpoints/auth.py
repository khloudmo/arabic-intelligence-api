from fastapi import APIRouter, Depends, HTTPException, status
from datetime import timedelta
from app.config import settings
from app.schemas import Token, LoginRequest
from app.services import authenticate_user, create_access_token
from app.core import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/login", response_model=Token)
async def login_for_access_token(request: LoginRequest):
    user = authenticate_user(request.username, request.password)
    if not user:
        logger.warning("Login failed for user", username=request.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    
    logger.info("Login successful", username=request.username)
    
    return Token(access_token=access_token, token_type="bearer")

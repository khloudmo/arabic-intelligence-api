from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import RequestValidationError
from slowapi import _rate_limit_exceeded_handler
from app.config import settings
from app.core import configure_logging, get_logger, set_request_id, limiter, RateLimitExceeded, SlowAPIMiddleware
from app.api import api_v1_router
from contextlib import asynccontextmanager
import time
import json

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Arabic Intelligence API...")
    yield
    logger.info("Shutting down Arabic Intelligence API...")


app = FastAPI(
    title=settings.project_name,
    openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    lifespan=lifespan
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.include_router(api_v1_router)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = time.time()
    set_request_id(request.headers.get("X-Request-ID"))
    
    path = str(request.url.path)
    method = request.method
    
    request_body = None
    if request.method in ["POST", "PUT", "PATCH"]:
        try:
            request_body = await request.json()
        except Exception:
            request_body = (await request.body()).decode("utf-8", errors="replace")
    
    logger.info(
        "Incoming request",
        method=method,
        path=path,
        query_params=dict(request.query_params),
        request_body=request_body
    )
    
    try:
        response = await call_next(request)
    except Exception as e:
        latency_ms = (time.time() - start_time) * 1000
        logger.error(
            "Request failed",
            method=method,
            path=path,
            latency_ms=latency_ms,
            error=str(e)
        )
        raise
    
    latency_ms = (time.time() - start_time) * 1000
    
    response_body = None
    try:
        body = b""
        async for chunk in response.body_iterator:
            body += chunk
        response_body = json.loads(body.decode("utf-8"))
        
        async def new_body_iterator():
            yield body
        
        response.body_iterator = new_body_iterator()
    except Exception:
        response_body = None
    
    logger.info(
        "Request completed",
        method=method,
        path=path,
        status_code=response.status_code,
        latency_ms=latency_ms,
        response_body=response_body
    )
    
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(
        "Validation error",
        path=str(request.url),
        errors=exc.errors()
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "body": exc.body}
    )


@app.exception_handler(RateLimitExceeded)
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    logger.warning(
        "Rate limit exceeded",
        path=str(request.url),
        client_ip=request.client.host
    )
    return _rate_limit_exceeded_handler(request, exc)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "Unhandled exception",
        path=str(request.url),
        error=str(exc)
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.project_name}", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

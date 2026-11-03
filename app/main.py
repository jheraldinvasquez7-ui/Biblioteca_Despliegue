import logging
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.database import engine
from app.core.exceptions import ErrorAplicacion
from app.routes.auth import limiter
from app.routes.auth import router as auth_router
from app.routes.autores import router as autores_router
from app.routes.categorias import router as categorias_router
from app.routes.health import router as health_router
from app.routes.libros import router as libros_router
from app.routes.prestamos import router as prestamos_router
from app.routes.reportes import router as reportes_router
from app.routes.socios import router as socios_router
from app.routes.usuarios import router as usuarios_router

settings = get_settings()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("biblioteca.api")

app = FastAPI(
    title="API Segura de Biblioteca",
    version="3.0.0",
    docs_url=None if settings.environment == "prod" else "/docs",
    redoc_url=None if settings.environment == "prod" else "/redoc",
    openapi_url=None if settings.environment == "prod" else "/openapi.json",
)
app.state.limiter = limiter
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = str(uuid4())
    request.state.request_id = request_id
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_id=%s method=%s path=%s", request_id, request.method, request.url.path)
        response = JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})
    elapsed_ms = (time.perf_counter() - started) * 1000
    response.headers["X-Request-ID"] = request_id
    logger.info("request_id=%s method=%s path=%s status=%s duration_ms=%.2f",
                request_id, request.method, request.url.path, response.status_code, elapsed_ms)
    return response


@app.exception_handler(ErrorAplicacion)
async def application_error_handler(request: Request, exc: ErrorAplicacion):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail}, headers=exc.headers)


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(status_code=429, content={"detail": "Demasiadas solicitudes; intente mas tarde"})


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception):
    logger.exception("request_id=%s error no controlado", getattr(request.state, "request_id", "-"))
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})


for route in (health_router, auth_router, autores_router, categorias_router,
              libros_router, socios_router, prestamos_router, reportes_router, usuarios_router):
    app.include_router(route, prefix="/api/v1")


@app.get("/", include_in_schema=False)
def root():
    return {"mensaje": "API segura de biblioteca", "documentacion": "/docs"}


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
    schema.setdefault("components", {}).setdefault("schemas", {})["ApiError"] = {
        "type": "object", "properties": {"detail": {"type": "string"}}, "required": ["detail"]
    }
    error_schema = {"description": "Error de autenticacion, permisos o recurso", "content": {
        "application/json": {"schema": {"$ref": "#/components/schemas/ApiError"}}}}
    for path_item in schema["paths"].values():
        for operation in path_item.values():
            if not isinstance(operation, dict) or "responses" not in operation:
                continue
            operation.setdefault("summary", operation.get("operationId", "API").split("_")[0].replace("-", " ").title())
            for code in ("401", "403", "404"):
                operation["responses"].setdefault(code, error_schema)
    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi

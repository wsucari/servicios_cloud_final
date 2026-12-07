"""API del prototipo: cursos, alumnos y matriculas sin duplicados."""

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import psycopg
from pydantic import BaseModel

from .alumnos import router as alumnos_router
from .database import database_connection
from .matriculas import router as matriculas_router


app = FastAPI(
    title="INUDI - Matrículas (prototipo local)",
    description="Pantallas y API de matrículas; ejecución local con réplicas Kubernetes.",
    version="0.4.0",
    telemetry={"tracing": False, "metrics": False, "logs": False},
)
app.include_router(alumnos_router)
app.include_router(matriculas_router)
STATIC = Path(__file__).resolve().parent / "static"
app.mount("/assets", StaticFiles(directory=STATIC), name="assets")
INSTANCE = os.getenv("POD_NAME", os.getenv("HOSTNAME", "local"))

logger = logging.getLogger("inudi.actividad")
logger.setLevel(logging.INFO)
logger.propagate = False
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())
    log_path = Path(os.getenv("APP_LOG_FILE", "/datos/logs/api.jsonl"))
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger.addHandler(logging.FileHandler(log_path, encoding="utf-8"))


class Curso(BaseModel):
    id: int
    codigo: str
    nombre: str
    descripcion: str
    activo: bool


@app.middleware("http")
async def registrar_actividad(request: Request, call_next):
    # Las sondas periodicas no son actividad academica del dataset de logs.
    if request.url.path in {"/health", "/ready"}:
        response = await call_next(request)
        response.headers["X-INUDI-Instancia"] = INSTANCE
        return response
    started = perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-INUDI-Instancia"] = INSTANCE
        return response
    finally:
        logger.info(json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "servicio": "matriculas-api",
            "instancia": INSTANCE,
            "metodo": request.method,
            "ruta": request.url.path,
            "estado_http": status_code,
            "latencia_ms": round((perf_counter() - started) * 1000, 3),
        }, ensure_ascii=False))


@app.get("/", include_in_schema=False)
def interfaz():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/api/v1", tags=["Inicio"])
def inicio():
    return {
        "sistema": "INUDI - Matrículas",
        "entorno": "prototipo local con datos ficticios",
        "etapa": "5 - Orquestación local; cursos, alumnos y matrículas",
        "interfaz": "/",
        "documentacion": "/docs",
        "cursos": "/api/v1/cursos",
        "alumnos": "/api/v1/alumnos",
        "matriculas": "/api/v1/matriculas",
    }


@app.get("/health", tags=["Estado"])
def salud():
    return {"status": "ok", "servicio": "matriculas-api", "version": "0.4.0"}


@app.get("/ready", tags=["Estado"])
def disponibilidad():
    try:
        with database_connection() as connection:
            connection.execute("SELECT 1 FROM alumnos LIMIT 0")
            connection.execute("SELECT 1 FROM matriculas LIMIT 0")
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="Base de datos no disponible") from None
    return {"status": "ready", "database": "connected"}


@app.get("/api/v1/cursos", response_model=list[Curso], tags=["Cursos"])
def listar_cursos():
    try:
        with database_connection() as connection:
            return connection.execute(
                "SELECT id, codigo, nombre, descripcion, activo FROM cursos ORDER BY id"
            ).fetchall()
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo consultar el catálogo") from None

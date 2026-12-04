"""Primera etapa: salud de la API y catálogo persistente de cursos ficticios."""

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request
import psycopg
from psycopg.rows import dict_row
from pydantic import BaseModel


app = FastAPI(
    title="INUDI - Matrículas (prototipo local)",
    description="Etapa 1: API y catálogo de prueba. Registro de matrículas pendiente.",
    version="0.1.0",
    telemetry={"tracing": False, "metrics": False, "logs": False},
)

logger = logging.getLogger("inudi.actividad")
logger.setLevel(logging.INFO)
logger.propagate = False
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())
    log_path = Path(os.getenv("APP_LOG_FILE", "/datos/logs/api.jsonl"))
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger.addHandler(logging.FileHandler(log_path, encoding="utf-8"))


def database_connection():
    return psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,
    )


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
        return await call_next(request)
    started = perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        logger.info(json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "servicio": "matriculas-api",
            "metodo": request.method,
            "ruta": request.url.path,
            "estado_http": status_code,
            "latencia_ms": round((perf_counter() - started) * 1000, 3),
        }, ensure_ascii=False))


@app.get("/", tags=["Inicio"])
def inicio():
    return {
        "sistema": "INUDI - Matrículas",
        "entorno": "prototipo local con datos ficticios",
        "etapa": "1 - API, conexión y catálogo",
        "documentacion": "/docs",
        "cursos": "/api/v1/cursos",
    }


@app.get("/health", tags=["Estado"])
def salud():
    return {"status": "ok", "servicio": "matriculas-api", "version": "0.1.0"}


@app.get("/ready", tags=["Estado"])
def disponibilidad():
    try:
        with database_connection() as connection:
            connection.execute("SELECT 1").fetchone()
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

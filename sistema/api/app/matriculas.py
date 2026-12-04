"""Matriculas transaccionales; la restriccion unica protege solicitudes concurrentes."""

from datetime import date, datetime, time, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, Path, Query
import psycopg

from .database import database_connection
from .schemas import MAX_ID, Matricula, MatriculaCrear


router = APIRouter(prefix="/api/v1/matriculas", tags=["Matrículas"])
SELECT = """
SELECT m.id, m.alumno_id, m.curso_id, m.fecha, m.estado,
       a.nombres || ' ' || a.apellidos AS alumno_nombre, a.email AS alumno_email,
       c.codigo AS curso_codigo, c.nombre AS curso_nombre
FROM matriculas m
JOIN alumnos a ON a.id = m.alumno_id
JOIN cursos c ON c.id = m.curso_id
"""


@router.post("", response_model=Matricula, status_code=201)
def registrar_matricula(payload: MatriculaCrear):
    try:
        with database_connection() as connection:
            student = connection.execute(
                "SELECT id, activo FROM alumnos WHERE id = %s FOR SHARE", (payload.alumno_id,),
            ).fetchone()
            if student is None:
                raise HTTPException(status_code=404, detail="Alumno no encontrado")
            if not student["activo"]:
                raise HTTPException(status_code=409, detail="El alumno no está activo")
            course = connection.execute(
                "SELECT id, activo FROM cursos WHERE id = %s FOR SHARE", (payload.curso_id,),
            ).fetchone()
            if course is None:
                raise HTTPException(status_code=404, detail="Curso no encontrado")
            if not course["activo"]:
                raise HTTPException(status_code=409, detail="El curso no está activo")
            created = connection.execute(
                "INSERT INTO matriculas (alumno_id, curso_id) VALUES (%s, %s) RETURNING id",
                (payload.alumno_id, payload.curso_id),
            ).fetchone()
            return connection.execute(SELECT + " WHERE m.id = %s", (created["id"],)).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="El alumno ya está matriculado en este curso") from None
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail="Alumno o curso no encontrado") from None
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo registrar la matrícula") from None


@router.get("", response_model=list[Matricula])
def listar_matriculas(
    alumno_id: int | None = Query(default=None, gt=0, le=MAX_ID),
    curso_id: int | None = Query(default=None, gt=0, le=MAX_ID),
    estado: Literal["ACTIVA"] | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    limite: int = Query(default=50, ge=1, le=100),
    desplazamiento: int = Query(default=0, ge=0, le=MAX_ID),
):
    if desde is not None and hasta is not None and desde > hasta:
        raise HTTPException(status_code=422, detail="La fecha desde no puede ser posterior a hasta")
    if hasta == date.max:
        raise HTTPException(status_code=422, detail="La fecha hasta excede el rango permitido")
    conditions = []
    parameters = []
    for column, value in (("alumno_id", alumno_id), ("curso_id", curso_id), ("estado", estado)):
        if value is not None:
            conditions.append("m." + column + " = %s")
            parameters.append(value)
    if desde is not None:
        conditions.append("m.fecha >= %s")
        parameters.append(datetime.combine(desde, time.min, tzinfo=timezone.utc))
    if hasta is not None:
        conditions.append("m.fecha < %s")
        parameters.append(datetime.combine(hasta + timedelta(days=1), time.min, tzinfo=timezone.utc))
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    parameters.extend([limite, desplazamiento])
    try:
        with database_connection() as connection:
            return connection.execute(
                SELECT + where + " ORDER BY m.id DESC LIMIT %s OFFSET %s", parameters,
            ).fetchall()
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo consultar las matrículas") from None


@router.get("/{matricula_id}", response_model=Matricula)
def consultar_matricula(matricula_id: int = Path(gt=0, le=MAX_ID)):
    try:
        with database_connection() as connection:
            enrollment = connection.execute(SELECT + " WHERE m.id = %s", (matricula_id,)).fetchone()
            if enrollment is None:
                raise HTTPException(status_code=404, detail="Matrícula no encontrada")
            return enrollment
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo consultar la matrícula") from None

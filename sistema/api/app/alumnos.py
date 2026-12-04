"""Registro y consulta de alumnos ficticios; identidad por correo normalizado."""

from fastapi import APIRouter, HTTPException, Path, Query
import psycopg

from .database import database_connection
from .schemas import MAX_ID, Alumno, AlumnoCrear


router = APIRouter(prefix="/api/v1/alumnos", tags=["Alumnos"])
FIELDS = "id, nombres, apellidos, email, fecha_registro, activo"


@router.post("", response_model=Alumno, status_code=201)
def crear_alumno(payload: AlumnoCrear):
    try:
        with database_connection() as connection:
            return connection.execute(
                "INSERT INTO alumnos (nombres, apellidos, email) VALUES (%s, %s, %s) RETURNING " + FIELDS,
                (payload.nombres, payload.apellidos, str(payload.email)),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Ya existe un alumno con ese correo electrónico") from None
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo registrar el alumno") from None


@router.get("", response_model=list[Alumno])
def listar_alumnos(
    buscar: str | None = Query(default=None, min_length=1, max_length=100),
    limite: int = Query(default=50, ge=1, le=100),
    desplazamiento: int = Query(default=0, ge=0, le=MAX_ID),
):
    parameters = []
    where = ""
    if buscar is not None:
        where = " WHERE (nombres || ' ' || apellidos) ILIKE %s OR email ILIKE %s"
        parameters.extend(["%" + buscar.strip() + "%"] * 2)
    parameters.extend([limite, desplazamiento])
    try:
        with database_connection() as connection:
            return connection.execute(
                "SELECT " + FIELDS + " FROM alumnos" + where + " ORDER BY id DESC LIMIT %s OFFSET %s",
                parameters,
            ).fetchall()
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo consultar a los alumnos") from None


@router.get("/{alumno_id}", response_model=Alumno)
def consultar_alumno(alumno_id: int = Path(gt=0, le=MAX_ID)):
    try:
        with database_connection() as connection:
            student = connection.execute("SELECT " + FIELDS + " FROM alumnos WHERE id = %s", (alumno_id,)).fetchone()
            if student is None:
                raise HTTPException(status_code=404, detail="Alumno no encontrado")
            return student
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo consultar al alumno") from None

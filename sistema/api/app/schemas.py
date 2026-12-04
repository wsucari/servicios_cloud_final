"""Contratos de entrada y salida de alumnos y matriculas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

MAX_ID = (1 << 63) - 1


class AlumnoCrear(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=254)

    @field_validator("nombres", "apellidos", mode="before")
    @classmethod
    def normalizar_nombre(cls, value):
        return " ".join(value.split()) if isinstance(value, str) else value

    @field_validator("email", mode="before")
    @classmethod
    def limpiar_correo(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("email")
    @classmethod
    def normalizar_correo(cls, value):
        return str(value).lower()


class Alumno(BaseModel):
    id: int
    nombres: str
    apellidos: str
    email: EmailStr
    fecha_registro: datetime
    activo: bool


class MatriculaCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")

    alumno_id: int = Field(gt=0, le=MAX_ID, strict=True)
    curso_id: int = Field(gt=0, le=MAX_ID, strict=True)


class Matricula(BaseModel):
    id: int
    alumno_id: int
    curso_id: int
    fecha: datetime
    estado: Literal["ACTIVA"]
    alumno_nombre: str
    alumno_email: EmailStr
    curso_codigo: str
    curso_nombre: str

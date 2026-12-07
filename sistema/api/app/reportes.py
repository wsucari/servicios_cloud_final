"""Consulta del ultimo corte de informacion publicado."""

from fastapi import APIRouter, HTTPException
import psycopg

from .database import database_connection

router = APIRouter(prefix="/api/v1/reportes", tags=["Reportes"])


@router.get("")
def consultar_reporte():
    try:
        with database_connection() as connection:
            row = connection.execute("SELECT fecha_corte, resumen FROM analisis_ejecuciones ORDER BY fecha_corte DESC, id DESC LIMIT 1").fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="Aún no hay un reporte disponible.")
            return {"fecha_corte": row["fecha_corte"], **row["resumen"]}
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="No se pudo consultar el reporte") from None

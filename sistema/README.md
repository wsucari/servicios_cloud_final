# Sistema de matrículas INUDI: primera etapa local

El prototipo de [Especificaciones](../docs/ESPECIFICACIONES.md) se construye por etapas. La base actual es Python/FastAPI y PostgreSQL en Docker Compose; la interfaz propuesta será HTML/CSS/JavaScript. La guía no obliga a usar un framework web particular: ver [Tecnología y lineamientos](../docs/TECNOLOGIA_Y_LINEAMIENTOS.md).

## Qué funciona ahora

- API versión `0.1.0` y documentación OpenAPI.
- `/health`: proceso de la API disponible.
- `/ready`: conexión real con PostgreSQL.
- `/api/v1/cursos`: catálogo persistente de tres cursos ficticios.
- Logs JSONL, respaldo SQL y restauración verificada en otra base local.

**No están implementados todavía alumnos, registro/consulta de matrículas, autenticación ni interfaz web de usuario.** `/docs` es la documentación de la API, no la plataforma educativa terminada.

## Ejecutar desde la raíz

```powershell
.\scripts\iniciar-local.ps1
```

Abrir <http://127.0.0.1:8010/docs>. La base de datos no publica el puerto 5432 al equipo; la API accede a ella mediante la red interna de Compose.

```powershell
python -B scripts/verificar_local.py
.\scripts\sincronizar.ps1 -Mensaje 'Avance del sistema local'
```

El verificador compara el catálogo con una restauración en otra base del mismo servidor. Aún falta probar el arranque real en la laptop. Ver [Configuración](../docs/CONFIGURACION.md) y [Sincronización](../docs/SINCRONIZACION.md).

## Siguiente etapa

Agregar alumnos ficticios y matrícula por curso, validar duplicados y después crear la interfaz web. Mantener backups, logs, documentación y bitácora actualizados junto con cada cambio.

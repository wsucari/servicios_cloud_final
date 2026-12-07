# Sistema de matrículas INUDI: segunda etapa local

El prototipo de [Especificaciones](../docs/ESPECIFICACIONES.md) se construye por etapas. La base actual es Python/FastAPI y PostgreSQL en Docker Compose; la interfaz propuesta será HTML/CSS/JavaScript. La guía no obliga a usar un framework web particular: ver [Tecnología y lineamientos](../docs/TECNOLOGIA_Y_LINEAMIENTOS.md).

Decisión del 2026-12-07: el sistema y sus componentes se ejecutarán completamente en esta única PC; no se publicarán en hosting ni proveedores cloud. Se mantiene GitHub para versionar todos los archivos. El siguiente paso es la interfaz web; ver [Plan completo](../docs/PLAN_DE_TRABAJO.md).

## Qué funciona ahora

- API versión `0.2.0` y documentación OpenAPI.
- `/health`: proceso de la API disponible.
- `/ready`: conexión real y disponibilidad de las tablas de alumnos/matrículas.
- `/api/v1/cursos`: catálogo persistente de tres cursos ficticios.
- `/api/v1/alumnos`: alta, búsqueda y consulta, con correo único normalizado.
- `/api/v1/matriculas`: registro y consultas con filtros, sin repetir alumno/curso.
- Logs JSONL, respaldo SQL y restauración verificada en otra base local.

**Todavía no hay autenticación ni interfaz web de usuario.** `/docs` permite probar los endpoints y documenta la API; no es la plataforma educativa terminada. Ver [contrato y ejemplos](../docs/API_LOCAL.md).

## Ejecutar desde la raíz

```powershell
.\scripts\iniciar-local.ps1
```

Abrir <http://127.0.0.1:8010/docs>. La base de datos no publica el puerto 5432 al equipo; la API accede a ella mediante la red interna de Compose.

```powershell
python -B scripts/verificar_matriculas.py
.\scripts\sincronizar.ps1 -Mensaje 'Avance del sistema local'
```

El verificador conserva datos ficticios y prueba duplicados secuenciales/concurrentes, restricciones SQL, filtros y restauración completa en otra base del mismo servidor en esta PC. Queda pendiente verificar la recreación completa en un entorno local independiente sin alterar el volumen actual. Ver [Configuración](../docs/CONFIGURACION.md) y [Sincronización](../docs/SINCRONIZACION.md).

## Siguiente etapa

Crear la interfaz web sobre estos endpoints. Mantener backups, logs, documentación y bitácora actualizados junto con cada cambio.

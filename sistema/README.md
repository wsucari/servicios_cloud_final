# Sistema de matrículas INUDI: tercera etapa local

El prototipo de [Especificaciones](../docs/ESPECIFICACIONES.md) se construye por etapas. La base actual es Python/FastAPI y PostgreSQL en Docker Compose; las pantallas son HTML/CSS/JavaScript locales. La guía no obliga a usar un framework web particular: ver [Tecnología y lineamientos](../docs/TECNOLOGIA_Y_LINEAMIENTOS.md).

Decisión del 2026-12-07: el sistema y sus componentes se ejecutarán completamente en esta única PC; no se publicarán en hosting ni proveedores cloud. Se mantiene GitHub para versionar todos los archivos. El paso 4 de recursos/red/recuperación está verificado; el siguiente es Kubernetes local. Ver [Plan completo](../docs/PLAN_DE_TRABAJO.md).

## Qué funciona ahora

- API versión `0.3.0` y documentación OpenAPI.
- `/`: pantallas de cursos, alumnos y matrículas; `/assets/`: recursos locales. Ver [uso de la interfaz](../docs/INTERFAZ_LOCAL.md).
- `/api/v1`: resumen JSON del sistema, anteriormente disponible en `/`.
- `/health`: proceso de la API disponible.
- `/ready`: conexión real y disponibilidad de las tablas de alumnos/matrículas.
- `/api/v1/cursos`: catálogo persistente de tres cursos ficticios.
- `/api/v1/alumnos`: alta, búsqueda y consulta, con correo único normalizado.
- `/api/v1/matriculas`: registro y consultas con filtros, sin repetir alumno/curso.
- Logs JSONL, respaldo SQL y restauración verificada en otra base local.

Las pantallas permiten buscar, registrar, filtrar y paginar; muestran avisos de validación y duplicados. **Todavía no hay autenticación ni reportes analíticos.** `/docs` permite probar los endpoints y documenta la API. Ver [contrato y ejemplos](../docs/API_LOCAL.md).

## Ejecutar desde la raíz

```powershell
.\scripts\iniciar-local.ps1
```

Abrir <http://127.0.0.1:8010/>; documentación técnica en `/docs`. La base de datos no publica el puerto 5432 al equipo; la API accede a ella mediante la red interna de Compose.

```powershell
python -B scripts/verificar_matriculas.py
python -B scripts/verificar_interfaz.py
.\scripts\sincronizar.ps1 -Mensaje 'Avance del sistema local'
```

El verificador conserva datos ficticios y prueba duplicados secuenciales/concurrentes, restricciones SQL, filtros y restauración en otra base del mismo servidor. El paso 4 también comprobó un PostgreSQL/API con contenedores y volumen nuevos sin alterar el principal. Ver [Recursos y recuperación](../docs/RECURSOS_Y_RECUPERACION_LOCAL.md), [Configuración](../docs/CONFIGURACION.md) y [Sincronización](../docs/SINCRONIZACION.md).

## Siguiente etapa

Preparar Kubernetes local con mediciones nuevas y cuotas ajustadas; la pila simultánea de Kubernetes, Spark y monitoreo todavía no está validada. Mantener respaldos, logs, documentación y bitácora actualizados junto con cada cambio.

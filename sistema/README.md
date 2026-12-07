# Sistema de matrículas INUDI: pantallas y Kubernetes local

El prototipo de [Especificaciones](../docs/ESPECIFICACIONES.md) se construye por etapas. La base actual es Python/FastAPI y PostgreSQL en Docker Compose; las pantallas son HTML/CSS/JavaScript locales. La guía no obliga a usar un framework web particular: ver [Tecnología y lineamientos](../docs/TECNOLOGIA_Y_LINEAMIENTOS.md).

Decisión del 2026-12-07: todo en esta PC, sin hosting ni proveedores cloud. Se mantiene GitHub para versionar todos los archivos. Pasos 0 a 5 comprobados; sigue dataset/Spark/reportes. Ver [Plan completo](../docs/PLAN_DE_TRABAJO.md).

## Qué funciona ahora

- API versión `0.4.0` y documentación OpenAPI; encabezado/log de instancia para comprobar réplicas.
- Dos pods en Kubernetes local, Service/balanceo, cuotas, sondas, NetworkPolicy y sustitución automática comprobados; misma base principal de Compose.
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
python -B scripts/kubernetes_local.py iniciar
```

Abrir <http://127.0.0.1:8010/>; documentación técnica en `/docs`. La base de datos no publica el puerto 5432 al equipo; la API accede a ella mediante la red interna de Compose.

```powershell
python -B scripts/verificar_matriculas.py
python -B scripts/verificar_interfaz.py
.\scripts\sincronizar.ps1 -Mensaje 'Avance del sistema local'
```

El verificador conserva datos ficticios y prueba duplicados secuenciales/concurrentes, restricciones SQL, filtros y restauración en otra base del mismo servidor. El paso 4 también comprobó un PostgreSQL/API con contenedores y volumen nuevos sin alterar el principal. Ver [Recursos y recuperación](../docs/RECURSOS_Y_RECUPERACION_LOCAL.md), [Configuración](../docs/CONFIGURACION.md) y [Sincronización](../docs/SINCRONIZACION.md).

## Siguiente etapa

Preparar dataset y Spark con mediciones/cuotas antes de integrarlo. La pila simultánea de Kubernetes, Spark y monitoreo todavía no está validada. Operación, comandos para volver a Compose y pruebas en [Kubernetes local](../docs/KUBERNETES_LOCAL.md).

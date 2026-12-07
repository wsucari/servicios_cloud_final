# Sistema de matrículas INUDI: pantallas y Kubernetes local

El prototipo de [Especificaciones](../docs/ESPECIFICACIONES.md) se construye por etapas. La base actual es Python/FastAPI y PostgreSQL en Docker Compose; las pantallas son HTML/CSS/JavaScript locales. La guía no obliga a usar un framework web particular: ver [Tecnología y lineamientos](../docs/TECNOLOGIA_Y_LINEAMIENTOS.md).

Decisión del 2026-12-07: todo en esta PC, sin hosting ni proveedores cloud. Se mantiene GitHub para versionar todos los archivos. Pasos 0 a 8 probados en su alcance y diseño/comparación del paso 9 documentados; siguen evidencias visuales pendientes y entregables. Ver [Plan completo](../docs/PLAN_DE_TRABAJO.md).

## Qué funciona ahora

- API con consulta de reportes; encabezado/log de instancia para comprobar réplicas. Swagger/OpenAPI y metadatos editoriales no se publican.
- Dos pods en Kubernetes local, Service/balanceo, cuotas, sondas, NetworkPolicy y sustitución automática comprobados; misma base principal de Compose.
- `/`: pantallas de cursos, alumnos, matrículas y reportes; `/assets/`: recursos locales. Ver [uso de la interfaz](../docs/INTERFAZ_LOCAL.md).
- `/api/v1`: resumen JSON del sistema, anteriormente disponible en `/`.
- `/health`: proceso de la API disponible.
- `/ready`: conexión real y disponibilidad de las tablas de alumnos/matrículas.
- `/api/v1/cursos`: catálogo persistente de tres cursos ficticios.
- `/api/v1/alumnos`: alta, búsqueda y consulta, con correo único normalizado.
- `/api/v1/matriculas`: registro y consultas con filtros, sin repetir alumno/curso.
- `/api/v1/reportes`: último corte analítico; Spark con Master/dos Workers por turnos, resultados contrastados.
- Logs JSONL, respaldo SQL y restauración verificada de cinco tablas/cuatro secuencias en otra base local.

Las pantallas permiten buscar, registrar, filtrar y paginar; muestran avisos de validación y duplicados. La autenticación sigue fuera del alcance. Los reportes muestran un corte fechado; el botón Actualizar no recalcula Spark. Ver [contrato y ejemplos](../docs/API_LOCAL.md).

## Ejecutar desde la raíz

```powershell
python -B scripts/kubernetes_local.py iniciar
```

Abrir <http://127.0.0.1:8010/>; contrato técnico interno en [API](../docs/API_LOCAL.md). La base de datos no publica el puerto 5432 al equipo; la API accede a ella mediante la red interna de Compose.

```powershell
python -B scripts/verificar_matriculas.py
python -B scripts/verificar_interfaz.py
.\scripts\sincronizar.ps1 -Mensaje 'Avance del sistema local'
```

El verificador conserva datos ficticios y prueba duplicados secuenciales/concurrentes, restricciones SQL, filtros y restauración en otra base del mismo servidor. El paso 4 también comprobó un PostgreSQL/API con contenedores y volumen nuevos sin alterar el principal. Ver [Recursos y recuperación](../docs/RECURSOS_Y_RECUPERACION_LOCAL.md), [Configuración](../docs/CONFIGURACION.md) y [Sincronización](../docs/SINCRONIZACION.md).

## Siguiente etapa

Paso 8 probado: carga/escalado/fallo; seguimiento probado por API y revisión visual pendiente. [Spark y reportes](../docs/ANALITICA_Y_REPORTES.md) ya están probados con aplicación pausada durante el cálculo. La pila simultánea de Kubernetes, Spark y monitoreo todavía no está validada. Operación, comandos para volver a Compose y pruebas en [Kubernetes local](../docs/KUBERNETES_LOCAL.md).

Para recalcular reportes: `python -B scripts/procesar_analitica.py`; después `python -B scripts/verificar_analitica.py`. Código de exportación/PySpark en `analitica/`; entradas/salidas/eventos en `datos/analitica/`. Las notas del desarrollo se conservan en documentación interna: [presentación](../docs/NORMAS_PRESENTACION.md).

Paso 7: instrumentación Prometheus en puerto interno 9000 por API, sin añadir notas/metadatos a las pantallas. [Seguimiento](../docs/MONITOREO_LOCAL.md) de seis objetivos y diez paneles, consulta real y recuperación verificadas por API; inspección visual pendiente. El paso 7 no cambió datos de negocio. En el paso 8 se conservó un alumno/matrícula adicional y se probaron carga/escalado/fallo.

[Carga, escalado y recuperación](../docs/PRUEBAS_CARGA_Y_RECUPERACION.md): `python -B scripts/probar_carga_local.py`. Conserva un alumno/matrícula nuevos y elimina de forma controlada un pod, con restauración SQL y evidencias. El modo normal queda en dos réplicas; el controlador no permanece residente. Figuras y capturas disponibles para el informe.

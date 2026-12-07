# Analítica y reportes: operación y evidencia

Documento interno del paso 6, comprobado el 2026-12-07, America/Lima. La interfaz mantiene identidad INUDI Perú y vocabulario de cursos, alumnos, matrículas y reportes; aplicar [Normas de presentación](NORMAS_PRESENTACION.md) al preparar entregables.

## Qué se implementó

1. Exportación de matrículas y solicitudes registradas en esta PC, con un corte fechado y archivos CSV.
2. Escenario generado separado, semilla 20261207: 100 000 matrículas y 200 000 solicitudes. Prueba el reparto de trabajo; no representa clientes ni se importa en la base operativa.
3. Spark Standalone: un Master, dos Workers y driver, con un ejecutor de un núcleo/512 MiB por Worker; ocho particiones y caché `MEMORY_ONLY` en cada entrada.
4. Agrupaciones por curso, hora Lima e incidencias HTTP; cada resultado se contrasta con una referencia independiente calculada con Python sin Spark.
5. Publicación de **solo el corte operativo** en `analisis_ejecuciones` de PostgreSQL. API y pantalla consultan el último corte publicado.
6. Respaldo lógico y restauración en una base independiente, comparación de las cinco tablas/cuatro secuencias y reanudación de Kubernetes.

## Cómo ejecutarlo

Con Docker Desktop iniciado y el sistema funcionando, desde la raíz:

```powershell
python -B scripts/procesar_analitica.py
python -B scripts/verificar_analitica.py
```

Abrir [Reportes](http://127.0.0.1:8010/#reportes). Se muestra la fecha del corte, matrículas, solicitudes, incidencias y tasa, distribución por curso y horario. Actualizar vuelve a consultar el corte guardado; no inicia Spark. Una nueva matrícula aparecerá en el siguiente cálculo.

El script respalda y pausa Kubernetes/API antes de exportar. PostgreSQL permanece activo. Inicia Master/dos Workers en red interna, espera su registro y ejecuta `spark-submit`. Al finalizar valida resultados, guarda el resumen, respalda/restaura, detiene Spark y reanuda el modo de aplicación inicial, incluso al manejar errores. El resultado solo se marca aprobado si también termina correctamente el cierre. No ejecutar dos trabajos simultáneos ni iniciar manualmente la API durante el cálculo.

La aplicación no atiende matrículas durante ese mantenimiento. No hay programación automática, analítica continua ni reanudación de un trabajo fallido. Una caída del script/PC exige revisar su evidencia y reanudar servicios antes de repetir con un nuevo identificador.

## Esquema y procedencia

| Entrada | Columnas CSV | Procedencia |
| --- | --- | --- |
| `matriculas.csv` | id, alumno_id, curso_id, codigo, nombre, fecha, estado | Consulta de matrículas unida al catálogo; fechas UTC normalizadas. No exporta nombres ni correos de alumnos. |
| `actividad.csv` | fecha, ruta, estado_http, latencia_ms | Archivos JSONL de `datos/logs/`; solicitudes `/api/v1/`, sin sondas de salud. |

`operacion/` contiene registros efectivamente guardados en **este entorno con datos ficticios**. Incluye solicitudes de pruebas funcionales, rechazos deliberados y consultas anteriores; su tasa de incidencias no es un indicador de producción ni de clientes reales. No se extrapola a disponibilidad empresarial.

`carga/` contiene registros generados con distribución aleatoria reproducible. No impone las restricciones de importación del negocio porque no se importa a `alumnos`/`matriculas`; es una entrada analítica independiente. Su tamaño fue elegido para comprobar particiones y caché con los recursos disponibles; la guía no obliga a esa cantidad de filas.

Cada directorio de ejecución incluye `manifest.json` con fecha, semilla, cantidades y SHA-256 de cada CSV; `esperado.json` en cada fuente; salidas agregadas JSON; planes/linaje; eventos completos de Spark; `dag.json`/`dag.mmd`; REST de ejecutores, etapas, trabajos y caché; muestras Docker y logs. El código y las configuraciones quedan junto con las entradas, sin datos necesarios únicamente en volúmenes.

## Resultado observado

Ejecución aprobada: **20261207T162536931468Z**, aplicación `app-20261207162627-0000`. Corte operativo: 2026-12-07 11:25:45, America/Lima.

| Comprobación | Resultado |
| --- | --- |
| Corte mostrado en el sistema | 35 matrículas, 310 solicitudes, 135 respuestas HTTP >= 400. |
| Matrículas por curso | Investigación científica 30; Gestión de proyectos 4; Análisis de datos 1. |
| Escenario generado | 100 000 matrículas y 200 000 solicitudes; sus cifras no aparecen como operaciones en el sistema. |
| Referencias independientes | Ambas fuentes coinciden exactamente en totales y agrupaciones. |
| Ejecutor worker-1 | 240 tareas completadas, ninguna fallida. |
| Ejecutor worker-2 | 159 tareas completadas, ninguna fallida. |
| DAG observado | 68 etapas enviadas, 32 trabajos; eventos y dependencias conservados. REST enumera también 40 etapas omitidas por reutilización. |
| Caché de las cuatro entradas | 32/32 particiones en memoria, 4 685 086 bytes, cero bytes de caché en disco. |
| Duración de la aplicación Spark | 84.762 s entre eventos de inicio/fin; excluye exportación, arranque, SQL, restauración y reanudación. |
| Respaldo/restauración | Cinco tablas y cuatro secuencias iguales en base independiente; aplicación reanudada y reporte HTTP igual a la salida Spark. |

La aplicación puede registrar nuevas consultas después del corte. Por eso las 310 solicitudes no se actualizan con cada visita a la pantalla; la fecha identifica los datos analizados.

## Recursos y ajuste tras el primer intento

Imagen oficial Apache Spark 3.5.10 con Java 17/Python 3, fijada por digest en `config/spark.env`; configuración completa en [Configuración](CONFIGURACION.md).

| Contenedor | Límite RAM / CPU | Pico observado RAM | Pico PIDs |
| --- | --- | ---: | ---: |
| Master | 256 MiB / 0.25 | 157.7 MiB | 31 |
| Worker 1, incluido su ejecutor | 896 MiB / 0.75 | 423.1 MiB | 166 |
| Worker 2, incluido su ejecutor | 896 MiB / 0.75 | 405.3 MiB | 166 |
| Driver | 768 MiB / 0.75 | 423.5 MiB | 273 |
| PostgreSQL | 512 MiB / 1 | 49.01 MiB | 7 |

22 muestras de Docker: suma simultánea entre **543.07 y 1437.87 MiB**. Los picos individuales no se suman como si ocurrieran a la vez. Kubernetes estaba detenido; las cifras excluyen Windows, procesos de Docker/WSL y caché del host. Los límites conjuntos son 3328 MiB, inferiores a los 3.74 GiB visibles en Docker, pero no representan reservas ni garantizan que toda la pila futura quepa.

El primer intento `20261207T162044108323Z` no terminó: Java agotó el límite de 180 hilos/PIDs (`unable to create native thread`, sin OOM kill de Docker). Se guardó el log y se detuvo el driver bloqueado; el cierre reanudó Kubernetes. Se ajustó a 320 PIDs por contenedor, `ActiveProcessorCount=2` y AQE deshabilitado para reducir pools. El segundo intento aprobó; se conservan íntegros los datos, salidas parciales y registros del primero. No se presenta ese intento como ejecución correcta.

## Evidencias y conservación

- [Resultado de ejecución y restauración](../evidencias/analitica/ejecucion-actual.json).
- [Verificación de archivos y HTTP](../evidencias/analitica/verificacion-http.json).
- [Manifiesto](../datos/analitica/20261207T162536931468Z/manifest.json), [ejecución REST](../datos/analitica/20261207T162536931468Z/salidas/ejecucion.json), [DAG](../datos/analitica/20261207T162536931468Z/dag.mmd), [dependencias de etapas](../datos/analitica/20261207T162536931468Z/dag.json) y [recursos](../datos/analitica/20261207T162536931468Z/recursos.json).
- [Resultados operativos](../datos/analitica/20261207T162536931468Z/salidas/operacion/resumen.json) y [resultados del escenario generado](../datos/analitica/20261207T162536931468Z/salidas/carga/resumen.json).
- [Revisión de pantallas y formularios](../evidencias/presentacion/revision-navegador.json) y [captura de reportes](../evidencias/presentacion/reportes.jpg).
- [Intento no aprobado](../evidencias/analitica/ejecucion-20261207T162044108323Z.json) y [log del driver](../datos/analitica/20261207T162044108323Z/driver-incidencia.log).

No se eliminaron datos, archivos derivados, temporales, contenedores ni volúmenes por considerarlos prescindibles. Spark queda detenido y Kubernetes con las dos API vuelve a atender 8010. La regla de Git incluye CSV, eventos, archivos ocultos CRC, logs y respaldos. El sincronizador genera un SQL actualizado antes de subir.

Fuentes técnicas consultadas: [Spark Standalone](https://spark.apache.org/docs/latest/spark-standalone.html), [imagen oficial Apache Spark](https://hub.docker.com/r/apache/spark/tags). No se contrató ni desplegó ningún servicio externo.

## Pendiente

Monitoreo del paso 7 implementado y probado por API. El paso 8 de carga/escalado/fallo ya fue probado y el paso 9 documental está preparado; continúan los entregables y evidencias visuales pendientes. El escenario analítico no equivale a la prueba de carga de la API, escalado o fallo integrado del paso 8. Tampoco demuestra continuidad ante la pérdida de esta PC ni satisface el despliegue cloud original de la guía.

Actualización del paso 7: Prometheus/Grafana ya están configurados y probados por API. El cierre/inicio Kubernetes pausa, exporta y reanuda también el seguimiento; Spark conserva su operación por turnos. [Monitoreo](MONITOREO_LOCAL.md). [Capturas del panel completadas](../evidencias/capturas/README.md).

## Evidencia visual del DAG completada

La revisión de la guía confirma que pide auditoría del DAG en la interfaz de telemetría/Spark UI. JSON, eventos y Mermaid conservados demuestran datos del DAG, tareas y caché, pero no sustituyen la captura de esa interfaz. Posteriormente se abrió el historial válido de la ejecución conservada y se capturó/revisó su DAG; [evidencias](../evidencias/capturas/README.md). No se reinició Spark durante esta revisión por tratarse de una auditoría de artefactos sobre una PC con memoria ajustada. [Detalle](REVISION_PREVIA_AL_INFORME.md).

## Actualización de cuotas y capturas

Las menciones anteriores a capturas pendientes describen el estado histórico. Ahora están [capturadas y revisadas](../evidencias/capturas/README.md). Se usan [discos de capacidad fija y cuotas de red](CUOTAS_DISCO_Y_RED.md), con exportación de logs/artefactos y respaldo de imágenes consistente integrado en el sincronizador. Mantener operación por turnos; no ejecutar directamente Compose sin preparar los dispositivos.

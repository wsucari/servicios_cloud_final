# Carga, escalado y recuperación: resultados y evidencias

Documento interno de operación. Ensayo del 2026-12-07, America/Lima, sobre la única PC del proyecto. Las figuras preparadas para el informe usan INUDI Perú y vocabulario técnico del servicio, sin etiquetas de preparación ni textos entre nosotros.

## Resultado comprobado

Ejecución **20261207T183318730499Z**, con [resultado completo](../evidencias/carga/resultado-actual.json), [resumen técnico](../evidencias/carga/20261207T183318730499Z/resumen-tecnico.json) y [protocolo previo](PROTOCOLO_CARGA_Y_FALLO.md). Pasaron los criterios definidos antes del ensayo: errores <=1 %, p95 <=1000 ms, al menos 90 % de envíos y recuperación <=60 s. No se rebajaron umbrales para aprobar.

| Periodo | Duración de tráfico | Objetivo | Lecturas | Errores inesperados | p95 cliente | p99 cliente |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dos réplicas fijas | 60 s | 12/s | 720 | 0 | 47 ms | 62 ms |
| Escalado habilitado | 90 s | 12/s | 1080 | 0 | 47 ms | 63 ms |
| Interrupción de un pod | 75 s | 12/s | 900 | 0 | 63 ms | 265 ms |

Total: **2700 lecturas**, sin errores inesperados ni reintentos de transporte del generador. Los 409 deliberados del registro concurrente se verifican aparte. Conexiones cerradas por solicitud, ocho operaciones simultáneas como máximo y timeout 3 s. No se obtuvo capacidad máxima ni se puede extrapolar a un número de usuarios de producción.

## Qué se probó

1. Respaldo y snapshot inicial. Un alumno ficticio, Elena Rojas Salazar, con correo único de prueba; ocho solicitudes concurrentes para matricularlo en un mismo curso produjeron una creación y siete rechazos 409.
2. Reposo de 20 s, carga fija con dos réplicas y la misma carga de lectura al habilitar la política de escalado.
3. Cambio **automático 2→3** a las 13:35:04, con tasa observada de 12.134 solicitudes/s. Tráfico atendido por las tres réplicas tras quedar listas. La tasa Prometheus es una estimación por ventana, no un conteo exacto de envíos.
4. A las 13:36:30 se solicitó eliminar de forma forzada el pod sin estado `matriculas-67c9f497b5-6kgc4`, después de guardar sus logs. Kubernetes creó otro UID y se observaron tres pods listos en **16.668 s**. Entre el inicio de la eliminación y esa observación se iniciaron **200 lecturas**, todas HTTP 200. La configuración de réplicas permaneció en tres.
5. Snapshot de las cinco tablas y cuatro secuencias idéntico antes/después de la interrupción, cuando el tráfico era solo de lectura. La matrícula conservó su ID y contenido. Después, otras ocho solicitudes duplicadas devolvieron 409 sin nueva matrícula.
6. Sin generador durante 135 s: cambio **automático 3→2** a las 13:39:10, con tasa observada 0/s. El ensayo terminó con dos pods listos.
7. Estado final con 3 cursos, 36 alumnos, 36 matrículas, tres migraciones y un reporte, conservando todas las filas anteriores. SQL restaurado en base independiente con cinco tablas/cuatro secuencias iguales. Grafana reanudado al terminar.

La eliminación forzada pide al API server borrar el objeto sin esperar confirmación completa del proceso. La evidencia demuestra reconciliación de pods, disponibilidad observada y conservación de datos; no demuestra un corte eléctrico ni permite afirmar cuándo terminó cada proceso físico. El tiempo medido incluye el comando y la espera hasta la siguiente muestra; no es un RTO empresarial garantizado.

## Política y alcance de la automatización

`scripts/escalado_local.py` consulta Prometheus y ajusta `deployment/matriculas` entre dos y tres réplicas. No se instaló HPA, metrics-server ni adaptador adicional; se eligió un controlador pequeño para esta PC. La guía pide política/demostración de escalado: estos umbrales y esta implementación son decisiones del proyecto.

- Subir si la tasa GET de negocio supera 6/s durante 15 s y Windows dispone de al menos 512 MiB libres.
- Bajar si permanece bajo 1/s durante 45 s; enfriamiento mínimo de 60 s entre cambios.
- Tasa con ventana de un minuto, primero `rate` por contador y luego suma; comprobar frescura de muestras. Sin métricas válidas no cambiar réplicas.
- No superar tres réplicas ni sus límites de 400m/192 MiB. El controlador funciona mientras se ejecuta el comando/ensayo; no queda un proceso residente ni escalado permanente después de cerrarlo.

```powershell
python -B scripts/probar_carga_local.py
python -B scripts/escalado_local.py --segundos 300
python -B scripts/graficar_pruebas.py
```

El primer comando conserva **otro alumno/matrícula por cada ejecución** y repite un fallo deliberado de un pod de aplicación. El segundo ejecuta únicamente la política durante el tiempo indicado, sin inyectar fallos; no lanzarlo a la vez que el ensayo. El tercero regenera figuras a partir del último resultado aprobado; dependencia de elaboración en `config/pruebas/requirements-graficos.txt` y caché en `tmp/graficos/`.

## Recursos y ajustes registrados

Primer intento **20261207T183128422204Z** detenido en la precondición de memoria; no creó registros ni generó carga. Windows estaba alrededor de 442 MiB libres, por debajo del margen inicial de 512 MiB. Se conserva [el resultado no aprobado](../evidencias/carga/20261207T183128422204Z/resultado.json) y su protocolo original.

Para el segundo intento se pausó solo la visualización Grafana, manteniendo Prometheus/Blackbox y los mismos umbrales/carga. Windows libre observado tras pausarla: unos 899 MiB. El objetivo de scrape Grafana estuvo inactivo durante la pausa intencional; esto no se interpreta como caída del servicio de matrículas. Al finalizar se reanudaron los tres servicios y se puede consultar todo el historial conservado.

Durante la fase de escalado, el usuario autorizó cerrar aplicaciones/procesos no utilizados. Se cerraron **17 procesos de Brave**: [medición y autorización](../evidencias/carga/liberacion-memoria.json), Windows libre de **574.18 a 1100.41 MiB** en esa comprobación. No se modificó WSL ni se detuvieron Docker, Kubernetes, PostgreSQL, Prometheus, antivirus o la aplicación de trabajo.

76 muestras durante el ensayo: Windows libre mínimo **448.32 MiB**, por encima del margen de continuidad de 384 MiB; nodo máximo **646.4 MiB**, por debajo de 2048 MiB. Suma simultánea de contenedores **690.49–794.51 MiB**, con Grafana pausado; el nodo incluye los pods, sin sumarlos otra vez. CPU del nodo máxima muestreada **132.09 % de un núcleo**, con límite de dos núcleos. No son máximos garantizados fuera del intervalo ni consumo total de Windows/WSL.

Cerrar Brave cambió el entorno entre periodos. La comparación de latencia es descriptiva: **no se atribuye una mejora o diferencia únicamente al número de réplicas**. No se demuestra que tres réplicas sean necesarias para 12 solicitudes/s ni que ese sea el límite de capacidad.

## Persistencia y recuperación de datos

Respaldo comprobado: [inudi-20261207T183951326644Z.sql](../datos/respaldos/inudi-20261207T183951326644Z.sql), SHA-256 `3aca5bdf62d82a9664f7998202abdd21afe9c00b854bba8071ff6316724cbd5f`; restaurado en `inudi_carga_20261207t183318730499z`. No se reinicializó el volumen ni se modificaron migraciones aplicadas.

La matrícula nueva y las solicitudes se guardan en [dataset del ensayo](../datos/datasets/prueba-carga-20261207T183318730499Z.json), logs y snapshots. Las secuencias pueden avanzar por inserciones duplicadas rechazadas antes/después del fallo; durante la ventana de solo lecturas se verificó igualdad exacta.

El reporte Spark sigue siendo su corte fechado anterior de 35 matrículas; no se recalculó ni se importaron datos masivos de carga. El estado transaccional actual tiene 36. El sincronizador exporta un SQL actualizado y archiva todo el historial TSDB/WAL y SQLite con servicios detenidos, antes de incluir los archivos en Git.

## Capturas y figuras para el informe

Se conservan **seis capturas reales** de Docker Desktop: [estado inicial](../evidencias/carga/capturas/01-estado-inicial.jpg), [carga/escalado](../evidencias/carga/capturas/02-carga-escalado.jpg), [tráfico y recuperación](../evidencias/carga/capturas/03-trafico-y-recuperacion.jpg), [estadísticas cargando](../evidencias/carga/capturas/04-estadisticas-del-nodo.jpg), [estadísticas completas](../evidencias/carga/capturas/05-estadisticas-verificadas-del-nodo.jpg) y [estado posterior](../evidencias/carga/capturas/06-recursos-despues-de-la-prueba.jpg). La cuarta conserva una pantalla de espera; para mostrar valores usar la quinta. Las imágenes prueban recursos de Docker, no el número de pods por sí solas.

También hay **tres figuras de mediciones**, cada una en PNG/SVG: [comportamiento de servicios](../evidencias/carga/20261207T183318730499Z/figuras/comportamiento-servicios.png), [CPU](../evidencias/carga/20261207T183318730499Z/figuras/cpu-del-nodo.png) y [respuestas/latencia](../evidencias/carga/20261207T183318730499Z/figuras/respuestas-y-latencia.png). Son gráficos de JSONL reales, no capturas de Grafana. El p95 por intervalos de cinco segundos puede superar el p95 global de un periodo sin contradicción: son agregaciones diferentes.

El [índice de figuras](../evidencias/carga/indice-figuras.json) conserva origen, archivos, dependencia y coincidencia temporal de las capturas con cada fase. Las muestras completas están en [muestras.jsonl](../evidencias/carga/20261207T183318730499Z/muestras.jsonl), cada solicitud en [http.jsonl](../evidencias/carga/20261207T183318730499Z/http.jsonl), y las decisiones en [controlador.jsonl](../evidencias/carga/20261207T183318730499Z/controlador.jsonl).

Chrome permitió inicialmente leer la ventana, pero el control volvió a detenerse al no poder determinar con certeza la URL; no se insistió ni se fabricó una captura de Grafana. La inspección visual de ese panel sigue pendiente. Las capturas Docker y figuras anteriores sí se obtuvieron y se guardan para preparar el informe.

## Qué queda pendiente

Paso 8 comprobado dentro de este alcance: política acotada, carga equivalente, fallo de pod, recuperación y persistencia. No incluye pérdida física de PC, recuperación del motor PostgreSQL ante caída, fallo de Worker Spark, disponibilidad cloud, alertas o un controlador siempre activo. El diseño/comparación de infraestructura del paso 9 está documentado; continúan entregables del paso 10, además de la revisión visual Grafana pendiente.

Referencias: [escalado Kubernetes](https://kubernetes.io/docs/tasks/run-application/scale-deployment/), [eliminación forzada y límites](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_delete/), [rate en Prometheus](https://prometheus.io/docs/prometheus/latest/querying/functions/) y [estadísticas Docker](https://docs.docker.com/reference/cli/docker/container/stats/).

La revisión previa corrigió el ID de Actualizar y referencias de color de Grafana, conservando los registros del ensayo original. La nueva API 0.6.1 fue verificada mediante lecturas/validación y datos intactos; no se atribuye a esa construcción un nuevo ensayo de 2700 lecturas. Lógica transaccional, métricas y cuotas no cambiaron. [Revisión](REVISION_PREVIA_AL_INFORME.md).

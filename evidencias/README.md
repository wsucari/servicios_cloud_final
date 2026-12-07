# Evidencias reales

Guardar capturas, comandos, salidas de procesamiento, logs y mediciones de las pruebas del prototipo. Indicar fecha, entorno, objetivo y resultado, y enlazar cada evidencia desde [Bitácora](../docs/BITACORA.md) y [Requisitos](../docs/REQUISITOS_Y_RUBRICA.md).

La carpeta `local/` conserva la evidencia de la primera etapa: entorno, referencias de imagen, respuestas de catálogo y respaldo/restauración. También se conserva la incidencia inicial de telemetría de FastAPI. Los resultados y las imágenes ilustrativas no deben presentarse como pruebas ejecutadas.

La segunda etapa añade `etapa-02.json` (última ejecución) y `etapa-02-<ejecucion>.json` (histórico completo): registro de alumnos, matrículas, duplicados, concurrencia, SQL y restauración. Las entradas ficticias utilizadas quedan en `datos/datasets/pruebas-matriculas-<ejecucion>.json` y las salidas de consola en `tmp/`.

La tercera etapa añade `etapa-03-navegador.json` y capturas JPEG de las pantallas, `etapa-03-http-restauracion.json`, consola de regresión, preparación de datos y pausa/reinicio manual de PostgreSQL. El [detalle de pruebas](../docs/INTERFAZ_LOCAL.md) distingue interfaz, HTTP/SQL y pendientes del módulo de resiliencia. La captura estrecha inicial se conserva junto con la corregida.

El paso 4 añade `etapa-04-recursos.json` y su histórico fechado (CPU/RAM/discos, cuotas y cinco muestras), más `etapa-04-recuperacion.json` y su histórico (red e instancia/volumen nuevos). Las salidas, SQL y snapshots completos del ensayo están en `datos/recuperacion/<ejecucion>/`; ver [resultados y límites](../docs/RECURSOS_Y_RECUPERACION_LOCAL.md). No son una prueba de recuperación automática o pérdida física de la PC.

`kubernetes/` conserva el paso 5: trazas JSONL, manifiestos generados de sonda, logs, estados/eventos, verificación fechada y actual, snapshots antes/después de sustituir el pod y mediciones. `local/etapa-05-*.txt` conserva consola, incluidos intentos fallidos resueltos. El [detalle del laboratorio](../docs/KUBERNETES_LOCAL.md) distingue dos pods y reconciliación en un nodo de la disponibilidad física y las pruebas integradas pendientes.

`analitica/` conserva ejecución aprobada, intento fallido y contraste HTTP del paso 6; el DAG, eventos y recursos están en `datos/analitica/<ejecucion>/`. `presentacion/` contiene capturas actuales de las cuatro vistas y formularios, auditoría de textos/desborde y consola. Las capturas antiguas se conservan como evidencia interna; no se reutilizan en entregables como imágenes actuales. Ver [analítica](../docs/ANALITICA_Y_REPORTES.md) y [regla de presentación](../docs/NORMAS_PRESENTACION.md).

`monitoreo/` conserva objetivos, consultas, restauración histórica/panel, recursos y revisión final; `local/etapa-07-*.txt` incluye arranques, errores y cierre/reinicio. Inspección visual/capturas no realizadas: [motivo](monitoreo/revision-visual.json). No se fabrican imágenes; API Grafana y consultas reales sí están verificadas.

`carga/` conserva protocolo y parámetros por intento, HTTP, muestras, decisiones, snapshots, Prometheus, resultados, liberación de memoria autorizada y capturas Docker. `carga/20261207T183318730499Z/figuras/` contiene gráficos derivados en PNG/SVG, identificados como figuras, no capturas de Grafana. La captura 04 conserva una espera; la 05 muestra estadísticas completas. [Índice y alcance](../docs/PRUEBAS_CARGA_Y_RECUPERACION.md).

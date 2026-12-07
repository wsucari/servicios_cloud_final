# Evidencias reales

Guardar capturas, comandos, salidas de procesamiento, logs y mediciones de las pruebas del prototipo. Indicar fecha, entorno, objetivo y resultado, y enlazar cada evidencia desde [Bitácora](../docs/BITACORA.md) y [Requisitos](../docs/REQUISITOS_Y_RUBRICA.md).

La carpeta `local/` conserva la evidencia de la primera etapa: entorno, referencias de imagen, respuestas de catálogo y respaldo/restauración. También se conserva la incidencia inicial de telemetría de FastAPI. Los resultados y las imágenes ilustrativas no deben presentarse como pruebas ejecutadas.

La segunda etapa añade `etapa-02.json` (última ejecución) y `etapa-02-<ejecucion>.json` (histórico completo): registro de alumnos, matrículas, duplicados, concurrencia, SQL y restauración. Las entradas ficticias utilizadas quedan en `datos/datasets/pruebas-matriculas-<ejecucion>.json` y las salidas de consola en `tmp/`.

La tercera etapa añade `etapa-03-navegador.json` y capturas JPEG de las pantallas, `etapa-03-http-restauracion.json`, consola de regresión, preparación de datos y pausa/reinicio manual de PostgreSQL. El [detalle de pruebas](../docs/INTERFAZ_LOCAL.md) distingue interfaz, HTTP/SQL y pendientes del módulo de resiliencia. La captura estrecha inicial se conserva junto con la corregida.

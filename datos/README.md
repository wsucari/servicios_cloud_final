# Datos del proyecto

- `datasets/`: entradas, datos generados y resultados analíticos reproducibles.
- `respaldos/`: exportaciones consistentes de PostgreSQL y metadatos de restauración.
- `logs/`: actividad JSONL de la API, escrita directamente dentro del repositorio.

Todos estos archivos se versionan. La primera base PostgreSQL contiene tres cursos ficticios definidos en `infraestructura/local/postgres/001_catalogo.sql`. `respaldos/ultimo.json` identifica el último SQL y su SHA-256; se conservan también los anteriores.

La exportación/restauración está implementada en `scripts/base_datos.py`. Se comprobó la restauración en otra base local; el ensayo en la laptop sigue pendiente. El dataset masivo para Spark todavía no está creado.

Los archivos físicos activos de PostgreSQL permanecen en el volumen Docker; los datos se trasladan entre equipos mediante los SQL consistentes, el esquema, los scripts y la configuración versionados, no copiando archivos físicos abiertos. Ver [Sincronización](../docs/SINCRONIZACION.md).

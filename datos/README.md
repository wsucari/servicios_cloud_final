# Datos del proyecto

- `datasets/`: entradas, datos generados y resultados analíticos reproducibles.
- `respaldos/`: exportaciones consistentes de PostgreSQL y metadatos de restauración.
- `logs/`: actividad JSONL de la API, escrita directamente dentro del repositorio.
- `logs/kubernetes/`: un JSONL por pod; se conserva aunque el pod sea sustituido. Los probes de salud/disponibilidad se excluyen como antes del dataset de actividad.
- `recuperacion/<ejecucion>/`: configuración ficticia, snapshots, comandos, logs y SQL de cada copia independiente del ensayo de recuperación; incluye sus datos de prueba exclusivos.

Todos estos archivos se versionan. PostgreSQL contiene el catálogo de tres cursos ficticios y las tablas de alumnos y matrículas añadidas en la migración 002. `respaldos/ultimo.json` identifica el último SQL y su SHA-256; se conservan también los anteriores.

La exportación/restauración está implementada en `scripts/base_datos.py`. Se comprobó la restauración de cursos, alumnos, matrículas, registro de migraciones y secuencias en otra base de esta PC. El paso 6 añade el escenario analítico reproducible de 100 000 matrículas y 200 000 solicitudes, separado de las operaciones registradas.

El paso 4 añadió la recuperación en un PostgreSQL nuevo con volumen independiente: se compararon las filas originales, se crearon un alumno/matrícula solo en la copia y se exportó todo a `recuperacion/<ejecucion>/respaldo-recuperado.sql`. El principal conservó 28 alumnos y 28 matrículas; la copia quedó con 29 de cada uno, respaldada y detenida. Ver [detalle del ensayo](../docs/RECURSOS_Y_RECUPERACION_LOCAL.md).

`datasets/pruebas-matriculas-*.json` conserva solicitudes ficticias usadas en las pruebas funcionales. Sus alumnos y matrículas se conservan también en la base y en los respaldos; no son datos reales de INUDI ni el dataset distribuido final.

Los archivos físicos activos de PostgreSQL permanecen en el volumen Docker; los datos se conservan y recuperan mediante los SQL consistentes, el esquema, los scripts y la configuración versionados, no copiando archivos físicos abiertos. Ver [Sincronización](../docs/SINCRONIZACION.md).

El paso 5 mantiene ese mismo PostgreSQL como fuente de las dos API en Kubernetes. Las pruebas añadieron cuatro alumnos y cuatro matrículas ficticios (uno por el verificador Kubernetes y tres por la regresión): principal con 32 de cada uno, exportado/restaurado. Esto no modifica la copia independiente del paso 4. Las cantidades son del cierre de esas pruebas, no un total fijo requerido por la guía.

`analitica/<ejecucion>/` conserva CSV, semilla, checksums, referencias Python, agregados Spark, planes/linaje, eventos, DAG, REST, logs y muestras. El corte operativo publicado tiene 35 matrículas/310 solicitudes en la ejecución 20261207T162536931468Z; los 100 000/200 000 generados no se importan a la base de negocio. Las pruebas de regresión de esta sesión añadieron tres alumnos/matrículas; la migración 003 normalizó nombres/códigos de prueba sin cambiar IDs y la 004 añadió la tabla de reportes. Cinco tablas/cuatro secuencias se restauraron y compararon. Ver [analítica](../docs/ANALITICA_Y_REPORTES.md).

`respaldos/monitoreo/<fecha>/` conserva íntegros TSDB/WAL y SQLite en archivo gzip, manifiesto SHA y logs, con servicios detenidos al copiar. `recuperacion/monitoreo/<ejecucion>/` conserva perfil de copia, evidencia y archivo final de la copia. Volúmenes son datos activos, no su única copia necesaria. Restauración de cada archivo y consulta histórica verificadas. [Monitoreo](../docs/MONITOREO_LOCAL.md).

Paso 8 añadió un alumno/matrícula ficticios (Elena Rojas Salazar): 36 de cada uno. Dataset `datasets/prueba-carga-20261207T183318730499Z.json`, SQL actualizado y restaurado en base nueva; cinco tablas/cuatro secuencias iguales. El reporte Spark conserva su corte anterior de 35 matrículas. Rechazos duplicados pueden adelantar secuencias sin crear filas; durante el fallo solo hubo lecturas y snapshots idénticos. [Detalle](../docs/PRUEBAS_CARGA_Y_RECUPERACION.md).

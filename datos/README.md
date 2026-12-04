# Datos del proyecto

- `datasets/`: entradas, datos generados y resultados analíticos reproducibles.
- `respaldos/`: exportaciones consistentes de la futura base de datos y metadatos de restauración.

Todos estos archivos se versionan. Todavía no hay dataset ni base de datos implementados. No confundir un directorio vacío de respaldos con un respaldo disponible.

Al introducir persistencia, guardar los scripts de exportación/restauración, la versión del esquema, la semilla de datos y una verificación en otro entorno. Actualizar [Sincronización](../docs/SINCRONIZACION.md) y la bitácora antes de declarar que los datos pueden recuperarse en la laptop.

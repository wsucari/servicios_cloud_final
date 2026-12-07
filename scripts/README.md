# Scripts del repositorio

| Script | Función |
| --- | --- |
| `verificar-versionado.ps1` | Compara los archivos físicos, incluidos ocultos e ignorados, con el índice Git. Excluye únicamente la metadata `.git`. No modifica archivos. |
| `sincronizar.ps1` | Incluye todos los archivos con `git add -f -A`, audita, crea commit cuando corresponde, sube y comprueba el commit remoto. `-SoloPreparar` no crea commit ni sube. |
| `iniciar-local.ps1` | Inicia PostgreSQL, restaura el último SQL si el equipo no tiene volumen, aplica migraciones y actualiza la API; genera un respaldo. |
| `detener-local.ps1` | Genera un respaldo y detiene los servicios sin eliminar datos ni volúmenes. |
| `base_datos.py` | Exporta SQL, verifica SHA-256 y restaura en una base destino. Puede encender temporalmente PostgreSQL para respaldar si estaba detenido. |
| `verificar_local.py` | Comprueba salud, catálogo, UTF-8, OpenAPI y datos restaurados en otra base local; conserva evidencia JSON. |
| `migrar_base_datos.py` | Aplica SQL numerados con registro SHA-256, respaldo previo y transacción; no reinicializa datos. |
| `verificar_matriculas.py` | Prueba alumnos/matrículas, duplicados concurrentes y por SQL, filtros y restauración de datos/secuencias; conserva datos y evidencias de cada ejecución. |
| `verificar_interfaz.py` | Comprueba seis recursos/rutas HTTP de la interfaz y restaura todas las tablas/secuencias en otra base de esta PC; no sustituye las pruebas visuales. |
| `preparar_datos_interfaz.py` | Añade y conserva 21 alumnos y 21 matrículas ficticios para comprobar paginación; registra dataset y genera respaldo. No hace falta ejecutarlo para usar el sistema. |
| `revisar_recursos.ps1` | Inventaría CPU/RAM/discos/runtime, cuotas, cgroup API y cinco muestras de consumo (2–10 con `-Muestras`); conserva última medición e histórico JSON. |
| `verificar_recuperacion_local.py` | Requiere principal iniciado; comprueba aislamiento, lo pausa, recupera en un volumen nuevo y localhost:8011, compara tablas/secuencias y prueba altas/duplicados. Exporta y detiene la copia, reanuda el principal intacto y conserva todos los artefactos. `--puerto` permite otro puerto libre. |

Usar desde la raíz según [Sincronización](../docs/SINCRONIZACION.md). Los scripts conservan rutas relativas al repositorio para permitir recuperación local sin depender de una unidad o nombre de carpeta particular.

`sincronizar.ps1` actualiza el respaldo antes de incluir los archivos cuando existe `datos/respaldos/ultimo.json`. Requiere Docker Desktop iniciado y Python 3.11 o posterior. Si PostgreSQL estaba detenido, se inicia solo para respaldar y se vuelve a detener; no se inicia la API en ese caso. Si el respaldo falla, no se continúa con la subida.

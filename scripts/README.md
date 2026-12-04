# Scripts del repositorio

| Script | Función |
| --- | --- |
| `verificar-versionado.ps1` | Compara los archivos físicos, incluidos ocultos e ignorados, con el índice Git. Excluye únicamente la metadata `.git`. No modifica archivos. |
| `sincronizar.ps1` | Incluye todos los archivos con `git add -f -A`, audita, crea commit cuando corresponde, sube y comprueba el commit remoto. `-SoloPreparar` no crea commit ni sube. |
| `iniciar-local.ps1` | Inicia PostgreSQL y API; restaura el último SQL si este equipo todavía no tiene el volumen local; genera un respaldo. |
| `detener-local.ps1` | Genera un respaldo y detiene los servicios sin eliminar datos ni volúmenes. |
| `base_datos.py` | Exporta SQL, verifica SHA-256 y restaura en una base destino. Puede encender temporalmente PostgreSQL para respaldar si estaba detenido. |
| `verificar_local.py` | Comprueba salud, catálogo, UTF-8, OpenAPI y datos restaurados en otra base local; conserva evidencia JSON. |

Usar desde la raíz según [Sincronización](../docs/SINCRONIZACION.md). Los scripts conservan rutas relativas al repositorio y no requieren la misma unidad o nombre de carpeta en la laptop.

`sincronizar.ps1` actualiza el respaldo antes de incluir los archivos cuando existe `datos/respaldos/ultimo.json`. Requiere Docker Desktop iniciado y Python 3.11 o posterior. Si PostgreSQL estaba detenido, se inicia solo para respaldar y se vuelve a detener; no se inicia la API en ese caso. Si el respaldo falla, no se continúa con la subida.

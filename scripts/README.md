# Scripts del repositorio

| Script | Función |
| --- | --- |
| `verificar-versionado.ps1` | Compara los archivos físicos, incluidos ocultos e ignorados, con el índice Git. Excluye únicamente la metadata `.git`. No modifica archivos. |
| `sincronizar.ps1` | Incluye todos los archivos con `git add -f -A`, audita, crea commit cuando corresponde, sube y comprueba el commit remoto. `-SoloPreparar` no crea commit ni sube. |

Usar desde la raíz según [Sincronización](../docs/SINCRONIZACION.md). Los scripts conservan rutas relativas al repositorio y no requieren la misma unidad o nombre de carpeta en la laptop.

Pendiente: cuando exista la base de datos, implementar su exportación y restauración consistentes e integrar el respaldo con el cierre de sesión. Los scripts actuales no hacen ese respaldo.

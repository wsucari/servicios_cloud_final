# Scripts del repositorio

| Script | Función |
| --- | --- |
| `verificar-versionado.ps1` | Compara los archivos físicos, incluidos ocultos e ignorados, con el índice Git. Excluye únicamente la metadata `.git`. No modifica archivos. |
| `sincronizar.ps1` | Incluye todos los archivos con `git add -f -A`, audita, crea commit cuando corresponde, sube y comprueba el commit remoto. `-SoloPreparar` no crea commit ni sube. |
| `iniciar-local.ps1` | Inicia PostgreSQL, restaura el último SQL si el equipo no tiene volumen, aplica migraciones y actualiza la API; genera un respaldo. |
| `detener-local.ps1` | Genera un respaldo y detiene los servicios sin eliminar datos ni volúmenes. |
| `base_datos.py` | Exporta SQL, verifica SHA-256 y restaura en una base destino. Puede encender temporalmente PostgreSQL para respaldar si estaba detenido. |
| `verificar_local.py` | Comprueba salud, catálogo, UTF-8, resumen JSON y datos restaurados en otra base local; conserva evidencia JSON. |
| `migrar_base_datos.py` | Aplica SQL numerados con registro SHA-256, respaldo previo y transacción; no reinicializa datos. |
| `verificar_matriculas.py` | Prueba alumnos/matrículas, duplicados concurrentes y por SQL, filtros y restauración de datos/secuencias; conserva datos y evidencias de cada ejecución. |
| `verificar_interfaz.py` | Comprueba seis recursos/rutas HTTP de la interfaz y restaura todas las tablas/secuencias en otra base de esta PC; no sustituye las pruebas visuales. |
| `preparar_datos_interfaz.py` | Añade y conserva 21 alumnos y 21 matrículas ficticios para comprobar paginación; registra dataset y genera respaldo. No hace falta ejecutarlo para usar el sistema. |
| `revisar_recursos.ps1` | Detecta Compose o Kubernetes; inventaría CPU/RAM/discos/runtime, cuotas/cgroup y 2–10 muestras (`-Muestras`). Separa mediciones Kubernetes de la evidencia del paso 4. |
| `verificar_recuperacion_local.py` | Requiere principal iniciado; comprueba aislamiento, lo pausa, recupera en un volumen nuevo y localhost:8011, compara tablas/secuencias y prueba altas/duplicados. Exporta y detiene la copia, reanuda el principal intacto y conserva todos los artefactos. `--puerto` permite otro puerto libre. |
| `kubernetes_local.py` | `iniciar`, `detener`, `estado`, `exportar`, `kubectl`: K3s/k3d con PostgreSQL principal conservado, configuración/políticas, trazas y estado exportado; no modifica contexto global. |
| `procesar_analitica.py` | Pausa aplicación, exporta/genera entradas, ejecuta Master/dos Workers/driver, valida/publica solo corte operativo, respalda/restaura y reanuda. Conserva intentos fallidos y temporales; no ejecutar concurrentemente. |
| `verificar_analitica.py` | Verifica SHA, referencias, dos ejecutores, caché en memoria, API de reportes y ausencia de notas/metadatos públicos; no crea registros. |
| `verificar_kubernetes_local.py` | Comprueba dos réplicas/balanceo, sonda aislada, matrícula, reemplazo de un pod sin estado y respaldo/restauración. Conserva un alumno/matrícula nuevos por ejecución y logs del pod eliminado. |

Usar desde la raíz según [Sincronización](../docs/SINCRONIZACION.md). Los scripts conservan rutas relativas al repositorio para permitir recuperación local sin depender de una unidad o nombre de carpeta particular.

`sincronizar.ps1` actualiza el respaldo antes de incluir los archivos cuando existe `datos/respaldos/ultimo.json`. Requiere Docker Desktop iniciado y Python 3.11 o posterior. Si PostgreSQL estaba detenido, se inicia solo para respaldar y se vuelve a detener; no se inicia la API en ese caso. Si el respaldo falla, no se continúa con la subida.

## Operación de seguimiento

- `monitoreo_local.py`: iniciar/detener/exportar/estado/restaurar; integra cuotas, descubrimiento y credencial en tmpfs. Archiva todo TSDB/WAL y SQLite con servicios detenidos; reanuda si correspondía.
- `archivo_monitoreo.py`: auxiliar sin red para archivo completo comprimido y restauración en volúmenes nuevos, SHA por archivo.
- `verificar_monitoreo.py`: 60 lecturas, seis objetivos, diez paneles, consulta Grafana y recuperación de historial/panel, exportando también la copia final. No crea alumnos/matrículas.

El sincronizador incluye el respaldo de seguimiento y el cierre general lo detiene. [Detalle](../docs/MONITOREO_LOCAL.md).

## Pruebas de carga y política acotada

- `probar_carga_local.py`: protocolo/parámetros guardados, 12 solicitudes/s, 2→3→2 automático, pod eliminado, integridad/duplicados y restauración SQL; conserva resultados fallidos y reanuda Grafana.
- `escalado_local.py --segundos 300`: política temporal basada en Prometheus con márgenes de memoria, sin HPA ni daemon.
- `graficar_pruebas.py`: tres figuras PNG/SVG desde registros reales y un índice de capturas; no genera capturas ficticias de interfaces.

El ensayo añade y conserva un alumno/matrícula por ejecución; no ejecutarlo simultáneamente con otro controlador. [Detalle](../docs/PRUEBAS_CARGA_Y_RECUPERACION.md).

## Diseño y revisión antes de entregar

- `calcular_diseno.py`: reproduce dimensionamiento, CAPEX/OPEX/TCO de 36 meses y sensibilidad desde parámetros y tarifas archivados; sin aprovisionamiento.
- `graficar_diseno.py`: cuatro figuras de propuesta/costos, en PNG/SVG; no capturas de infraestructura instalada.
- `revisar_preentrega.py`: comprueba servicio actual, identidad de recursos publicados, IDs/SVG, JavaScript, integridad/migraciones, fuentes/resultados Spark, registros de carga y consultas de los diez paneles. No añade datos válidos ni ejecuta carga/fallos/Spark. El resultado separa comprobaciones técnicas de preparación para entregar.

Los verificadores de etapas conservan sus alcances y algunos añaden datos o interrumpen servicios: no ejecutarlos como una batería indiscriminada antes de una demo. La [revisión previa](../docs/REVISION_PREVIA_AL_INFORME.md) identifica qué se volvió a comprobar y qué queda pendiente.

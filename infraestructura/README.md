# Infraestructura del prototipo

Aquí se conservarán Dockerfiles, manifiestos de orquestación, configuración de Spark y monitoreo para ejecución local. Por decisión del 2026-12-07 no se desplegará el sistema en proveedores cloud o hosting externo.

Implementado: `local/compose.yaml`, con API FastAPI y PostgreSQL, healthchecks, redes separadas, CPU/RAM limitadas y persistencia. `local/postgres/001_catalogo.sql` inicializa los tres cursos ficticios al crear por primera vez el volumen. `local/postgres/migraciones/002_alumnos_matriculas.sql` añade alumnos, matrículas y restricciones sin modificar los cursos existentes.

La imagen `inudi-matriculas-api:0.3.0` incluye las pantallas y recursos locales; no requiere un servicio web adicional. Se mantienen puerto 8010, redes y cuotas anteriores.

Las migraciones se ejecutan con `scripts/migrar_base_datos.py`, automáticamente desde el inicio local: respaldo previo a cambios, transacción, bloqueo asesor y SHA-256. No editar una migración ya aplicada; los cambios posteriores requieren otro archivo numerado.

`recuperacion/compose.yaml` define la copia del paso 4 con proyecto, redes, volumen, puerto loopback y logs independientes. El verificador pausa el principal durante el ensayo, exporta/detiene la copia y reanuda el principal intacto; no elimina recursos ni volúmenes.

Kubernetes, Spark, Prometheus, Grafana y la topología completa siguen pendientes. El [inventario y ensayo local](../docs/RECURSOS_Y_RECUPERACION_LOCAL.md) están comprobados; la pila futura simultánea requiere pruebas nuevas. Compose actual no demuestra alta disponibilidad física del equipo.

La [Arquitectura](../docs/ARQUITECTURA.md) describe el objetivo completo. Cada configuración nueva debe acompañarse de comandos reproducibles, recursos usados y actualización del [Registro de configuración](../docs/CONFIGURACION.md).

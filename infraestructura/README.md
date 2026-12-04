# Infraestructura del prototipo

Aquí se conservarán Dockerfiles, manifiestos de orquestación, configuración de Spark, monitoreo y aprovisionamiento cloud que se implementen.

Implementado: `local/compose.yaml`, con API FastAPI y PostgreSQL, healthchecks, redes separadas, CPU/RAM limitadas y persistencia. `local/postgres/001_catalogo.sql` inicializa los tres cursos ficticios al crear por primera vez el volumen. `local/postgres/migraciones/002_alumnos_matriculas.sql` añade alumnos, matrículas y restricciones sin modificar los cursos existentes.

Las migraciones se ejecutan con `scripts/migrar_base_datos.py`, automáticamente desde el inicio local: respaldo previo a cambios, transacción, bloqueo asesor y SHA-256. No editar una migración ya aplicada; los cambios posteriores requieren otro archivo numerado.

Kubernetes, Spark, Prometheus, Grafana y la red cloud siguen pendientes. Compose local es la primera etapa, no una demostración de alta disponibilidad empresarial.

La [Arquitectura](../docs/ARQUITECTURA.md) describe el objetivo completo. Cada configuración nueva debe acompañarse de comandos reproducibles, recursos usados y actualización del [Registro de configuración](../docs/CONFIGURACION.md).

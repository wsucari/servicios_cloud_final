# Infraestructura del prototipo

Aquí se conservarán Dockerfiles, manifiestos de orquestación, configuración de Spark, monitoreo y aprovisionamiento cloud que se implementen.

Implementado: `local/compose.yaml`, con API FastAPI y PostgreSQL, healthchecks, redes separadas, CPU/RAM limitadas y persistencia. `local/postgres/001_catalogo.sql` inicializa el esquema y los tres cursos ficticios al crear por primera vez el volumen.

Kubernetes, Spark, Prometheus, Grafana y la red cloud siguen pendientes. Compose local es la primera etapa, no una demostración de alta disponibilidad empresarial.

La [Arquitectura](../docs/ARQUITECTURA.md) describe el objetivo completo. Cada configuración nueva debe acompañarse de comandos reproducibles, recursos usados y actualización del [Registro de configuración](../docs/CONFIGURACION.md).

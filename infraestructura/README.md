# Infraestructura del prototipo

Aquí se conservarán Dockerfiles, manifiestos de orquestación, configuración de Spark y monitoreo para ejecución local. Por decisión del 2026-12-07 no se desplegará el sistema en proveedores cloud o hosting externo.

Implementado: `local/compose.yaml`, con API FastAPI y PostgreSQL, healthchecks, redes separadas, CPU/RAM limitadas y persistencia. `local/postgres/001_catalogo.sql` inicializa los tres cursos ficticios al crear por primera vez el volumen. `local/postgres/migraciones/002_alumnos_matriculas.sql` añade alumnos, matrículas y restricciones sin modificar los cursos existentes.

La imagen `inudi-matriculas-api:0.6.1` incluye pantallas/API y encabezado de instancia. Se mantiene puerto 8010; en el modo Kubernetes lo atiende el Service por el proxy k3d y la API Compose queda detenida.

Las migraciones se ejecutan con `scripts/migrar_base_datos.py`, automáticamente desde el inicio local: respaldo previo a cambios, transacción, bloqueo asesor y SHA-256. No editar una migración ya aplicada; los cambios posteriores requieren otro archivo numerado.

`recuperacion/compose.yaml` define la copia del paso 4 con proyecto, redes, volumen, puerto loopback y logs independientes. El verificador pausa el principal durante el ensayo, exporta/detiene la copia y reanuda el principal intacto; no elimina recursos ni volúmenes.

`kubernetes/aplicacion.yaml` define namespace, dos API, Service/NodePort, sondas, recursos y políticas. `scripts/kubernetes_local.py` mantiene PostgreSQL principal fuera del clúster y genera su conexión actual. [Kubernetes local](../docs/KUBERNETES_LOCAL.md) está probado; Spark está probado por turnos con aplicación detenida; Prometheus/Grafana implementados; pila simultánea completa no probada. Ninguna réplica en esta PC demuestra continuidad ante su pérdida física.

La [Arquitectura](../docs/ARQUITECTURA.md) describe el objetivo completo. Cada configuración nueva debe acompañarse de comandos reproducibles, recursos usados y actualización del [Registro de configuración](../docs/CONFIGURACION.md).

`spark/compose.yaml` y `config/spark.env`: imagen Apache Spark fijada por digest, Master/dos Workers/driver con cuotas, red interna sin puertos host y directorios del repositorio montados para entradas, resultados, eventos y temporales. [Operación y evidencia](../docs/ANALITICA_Y_REPORTES.md). El ejecutor pausa y reanuda la aplicación; los contenedores Spark quedan conservados y detenidos.

`monitoreo/compose.yaml` y `acceso-kubernetes.yaml`: Prometheus/Grafana/Blackbox con cuotas y RBAC de lectura. TLS y recogida individual de API; puertos host loopback 9090/3010. [Operación, recuperación y recursos](../docs/MONITOREO_LOCAL.md). No hay socket Docker montado en servicios de seguimiento.

Paso 8: no se añadieron servicios ni HPA. La política temporal ajusta el Deployment existente de dos a tres; Grafana se pausa durante carga y se reanuda al terminar, manteniendo Prometheus/Blackbox. Límites existentes conservados. [Ensayo comprobado](../docs/PRUEBAS_CARGA_Y_RECUPERACION.md).

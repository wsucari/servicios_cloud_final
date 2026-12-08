# Arquitectura propuesta

Documento interno. Pasos 0 a 8 probados en esta única PC: API con dos réplicas Kubernetes, PostgreSQL principal y analítica Spark por turnos. Aplicación más monitoreo medidos; Spark por turnos y pila simultánea completa no probada. Ver [Analítica](ANALITICA_Y_REPORTES.md), [Kubernetes](KUBERNETES_LOCAL.md) y [Plan](PLAN_DE_TRABAJO.md).

## Base local implementada

La [recuperación desde un clon](LEVANTAR_DESDE_CLON.md) conserva un manifiesto ligero en `datos/imagenes-docker/`: ocho imágenes públicas se descargan por digest y API/cuotas se construyen desde las fuentes. Las capas Docker no se suben por decisión explícita del usuario. Las seis imágenes ext4, SQL y TSDB/WAL/SQLite sí se conservan completos en Git. El arranque prepara contenedores, restaura solo discos faltantes y regenera las identidades y conexiones Kubernetes. No añade componentes de negocio ni otro equipo al clúster. Perfil comprobado: Windows x64, Docker Linux/amd64 y servicios por turnos.

El modo normal mantiene PostgreSQL en Compose y dos pods FastAPI/interfaz en K3s/k3d. La entrada loopback:8010 pasa por el proxy y Service NodePort. El Service/EndpointSlice `postgres` dirige a la base principal por red interna, sin publicar 5432. La API Compose queda detenida. En el modo analítico se pausa Kubernetes/API, se exporta el corte y se ejecutan Master, dos Workers y driver en Compose. Se valida y publica el resumen operativo en PostgreSQL, se respaldan/restauran las cinco tablas y cuatro secuencias, se detiene Spark y se reanuda el modo inicial. Persistencia, entradas, salidas, temporales y logs quedan en el repositorio. Prometheus/Grafana/Blackbox implementados; despliegue externo fuera del alcance.

Relaciones implementadas: `alumnos (1) -> (N) matriculas (N) <- (1) cursos`. El correo normalizado de alumno y el par alumno/curso tienen restricciones únicas. Se valida actividad de ambas referencias dentro de la transacción de matrícula. Una migración versionada añade estas entidades a los volúmenes existentes sin reinicializar el catálogo.

## Componentes

| Componente | Responsabilidad | Consideraciones |
| --- | --- | --- |
| Entrada localhost y balanceo | Recibir tráfico del usuario y distribuirlo. | Publicar solo la entrada necesaria en esta PC y aislar procesamiento/datos dentro del laboratorio. |
| Interfaz web | Consultar cursos, alumnos, matrículas y reportes. | HTML/CSS/JavaScript locales; consulta resultados persistidos sin lanzar Spark. |
| Servicio de matrículas | Validar y registrar operaciones. | Dos réplicas sin estado probadas, con sondas, cuotas y balanceo. La cantidad es decisión del prototipo. |
| Servicio de reportes | Exponer el último corte agregado. | Router de la misma API, no otro contenedor; lee `analisis_ejecuciones` en PostgreSQL. |
| PostgreSQL | Persistencia transaccional del prototipo. | Cursos, alumnos y matrículas implementados; integridad, respaldo y restauración a otra base local comprobados. |
| Archivos de datos | Conservar datasets, exportaciones y resultados. | Carpetas/volúmenes de esta PC compartidos entre contenedores y respaldados en el repositorio. |
| Spark Master + 2 Workers | Distribuir el análisis de matrículas y actividad. | Dos ejecutores en hosts distintos, ocho particiones y caché MEMORY_ONLY; driver separado. Se conserva REST, eventos, DAG y contraste Python. |
| Prometheus y exportadores | Recolectar y almacenar métricas temporales. | Incluir métricas del host y de solicitudes de la aplicación. |
| Grafana | Visualizar métricas y comportamiento de pruebas. | CPU, RAM, latencia y disponibilidad como mínimo. |
| Kubernetes local | Orquestación, réplicas y recuperación. | K3s 1.37.3+k3s1 con k3d 5.9.0, un nodo de 2 CPU/2.5 GiB y proxy 64 MiB; sustitución de pod comprobada. |

## Flujo de datos propuesto

```mermaid
flowchart TD
    Usuario[Usuario de prueba] --> Entrada[Entrada local y balanceo]
    Entrada --> Web[Interfaz web]
    Web --> Matriculas[Servicio de matriculas con replicas]
    Matriculas --> BD[Base de datos persistente]
    BD --> Exportacion[Exportacion consistente de datos]
    Historico[Dataset historico de prueba] --> Archivos[Archivos compartidos locales]
    Exportacion --> Archivos
    Archivos --> Spark[Spark Master y 2 Workers]
    Spark --> Resultados[Resumen validado en PostgreSQL]
    Resultados --> Reportes[Servicio de reportes]
    Web --> Reportes
    Matriculas -. metricas .-> Prometheus[Prometheus TSDB]
    Nodos[Metricas de nodos y servicios] -. metricas .-> Prometheus
    Prometheus --> Grafana[Dashboards Grafana]
```

Las redes implementadas son internas y no equivalen a una VPC de proveedor. El diagrama muestra el flujo lógico: aplicación y Spark funcionan por turnos; Prometheus/Grafana están implementados; Spark pausa también seguimiento. El escenario generado de carga se procesa con Spark pero sus cifras no pasan al reporte operativo. No hay una máquina física por componente.

## Integración local y límites comprobados

API, interfaz, PostgreSQL, Kubernetes, Spark, Prometheus y Grafana se ejecutan en esta única PC con los modos secuenciales documentados. GitHub conserva archivos e historial. El aprovisionamiento de proveedores y la contratación de hosting quedan fuera del alcance.

La medición del paso 4 confirmó 7.83 GiB RAM física y 3.74 GiB visibles en Docker, con aproximadamente 536–551 MiB libres en Windows durante las muestras. Los ensayos se ejecutan secuencialmente y Kubernetes tiene un nodo configurado; no se ha verificado capacidad suficiente para toda la pila simultánea. La topología tiene un solo host físico y una única fuente de datos de negocio. Ver [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md).

Los Workers de Spark son dos contenedores con un ejecutor cada uno sobre esta PC. El procesamiento distribuido entre ellos no demuestra continuidad ante la pérdida física del host. El cálculo pausa la atención de matrículas y debe programarse como mantenimiento; no existe actualización analítica continua ni recuperación automática del trabajo por el script.

La guía original pide un prototipo híbrido/cloud. Este laboratorio es la adaptación elegida por el usuario; la conformidad académica de ese cambio no está confirmada. La [comparación económica con nube](COMPARACION_TECNICA_Y_ECONOMICA.md) está preparada como análisis documental, sin despliegue.

## Pruebas previstas

1. Comprobar el flujo completo de matrícula y consulta.
2. Procesar el dataset y validar los resultados contra valores de referencia conocidos.
3. Mostrar métricas y aplicar carga controlada para evaluar escalabilidad.
4. Eliminar una réplica del servicio y registrar recuperación automática y solicitudes atendidas.
5. Evaluar una caída de Worker o nodo lógico dentro de esta PC cuando la capacidad y la persistencia permitan probarla; no representa la pérdida del host físico.

La persistencia de un disco no demuestra por sí sola alta disponibilidad de la base de datos. Si el prototipo conserva puntos únicos de fallo, deben quedar identificados en el informe y no presentarse como capacidades implementadas.

## Respaldos y recuperación local

Los archivos y el código viven en este repositorio. `scripts/base_datos.py` exporta PostgreSQL a `datos/respaldos/`, conserva versiones y registra el último SQL con SHA-256. El cierre de sesión de Git actualiza ese respaldo. El arranque en un entorno local sin volumen restaura la copia versionada antes de iniciar la API.

Se verificó la restauración de cursos, alumnos, matrículas, registro de migraciones y secuencias en otra base local y después en un PostgreSQL con contenedores, redes y volumen nuevos. Durante el segundo ensayo el principal estuvo pausado: la copia no montó su volumen y atendió sus propios datos en localhost:8011. La copia quedó exportada y detenida, y el principal volvió saludable sin cambios. Es un modo de mantenimiento, no una segunda fuente activa de negocio ni disponibilidad física. Los logs principales están en `datos/logs/`; los de cada copia, junto con su SQL y snapshots, en `datos/recuperacion/<ejecucion>/`.

## Seguimiento implementado

Prometheus/Grafana/Blackbox en Compose con cuotas, junto a Kubernetes/PostgreSQL. Descubrimiento de pods por RBAC de lectura y recolección individual vía proxy Kubernetes/TLS del puerto 9000; no se usa una dirección balanceada como única réplica. API expone contadores/histogramas y cgroup sin alumnos/correos/IDs de URL. Blackbox comprueba NodePort `/ready` y conexión SQL; Grafana consulta Prometheus. Solo entradas loopback 9090/3010.

TSDB/WAL y SQLite se archivan completos con servicios detenidos; copia nueva con historial y panel iguales, exportada y detenida. Inicio/cierre Kubernetes y sincronizador integran respaldo; Spark pausa seguimiento. Fallar el inicio del seguimiento no detiene una aplicación Kubernetes saludable. [Pruebas y límites](MONITOREO_LOCAL.md). El paso 7 no instrumentó continuamente Windows/PostgreSQL/Spark ni implementó alertado; el paso 8 añade política de escalado acotada.

## Escalado y fallo controlado

Controlador local iniciado por comando consulta Prometheus y ajusta el Deployment 2–3; no es HPA ni proceso residente. Respeta frescura, enfriamiento y margen de Windows; réplicas conservan cuotas. En ensayo, Grafana se pausa para liberar memoria mientras Prometheus/Blackbox siguen capturando; al terminar vuelve a iniciarse. Se elimina un pod sin estado y Kubernetes lo reconcilia con otro UID; PostgreSQL permanece como única fuente. [Carga, métricas, datos y límites comprobados](PRUEBAS_CARGA_Y_RECUPERACION.md).

## Diseño empresarial documental

[Infraestructura física](DISENO_DATA_CENTER.md): tres hosts con una VM Kubernetes 8 vCPU/32 GiB por host, tres API/PostgreSQL/control, dos Workers, almacenamiento en espejo, redes A/B y respaldo externo. Se pausa Spark al perder un host; la base requeriría replicación y elección de primario con exclusión del anterior. [Alternativa Azure](COMPARACION_TECNICA_Y_ECONOMICA.md): tres VM del mismo presupuesto lógico en tres zonas, discos independientes y Blob GRS. La separación geográfica es mayor que la de una sala: no se afirma equivalencia de dominios de fallo.

Las cuatro figuras están en [evidencias/diseno/figuras](../evidencias/diseno/figuras/). El único despliegue real sigue siendo esta PC, con PostgreSQL único y modos secuenciales; no se cambiaron sus réplicas, cuotas, red ni servicios por este diseño.

La [revisión previa](REVISION_PREVIA_AL_INFORME.md) no añade componentes: corrige la asociación del botón Actualizar y la interpretación de indicadores del panel. Dos API actualizadas y datos intactos; se conservan los límites de recursos, el PostgreSQL único y el procesamiento por turnos. Se completaron [capturas reales Grafana y DAG Spark UI](../evidencias/capturas/README.md). Los datos persistentes ahora usan [discos ext4 acotados y TBF/IFB](CUOTAS_DISCO_Y_RED.md); la base principal sigue siendo única.

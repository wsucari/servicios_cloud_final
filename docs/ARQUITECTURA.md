# Arquitectura propuesta

Estado: arquitectura objetivo local, por decisión del usuario del 2026-12-07; segunda etapa de la API implementada. No habrá despliegue en nube. El dimensionamiento de la pila local sigue pendiente. Ver [Configuración](CONFIGURACION.md) y [Plan completo](PLAN_DE_TRABAJO.md).

## Base local implementada

Docker Compose inicia FastAPI y PostgreSQL en un solo equipo. La API publica `127.0.0.1:8010`, consulta cursos, registra/consulta alumnos y matrículas y escribe logs en el repositorio. PostgreSQL usa red interna y volumen persistente; sus datos se exportan a SQL versionados. No hay todavía interfaz, réplicas, Kubernetes, Spark, reportes, dashboards ni nube.

Relaciones implementadas: `alumnos (1) -> (N) matriculas (N) <- (1) cursos`. El correo normalizado de alumno y el par alumno/curso tienen restricciones únicas. Se valida actividad de ambas referencias dentro de la transacción de matrícula. Una migración versionada añade estas entidades a los volúmenes existentes sin reinicializar el catálogo.

## Componentes

| Componente | Responsabilidad | Consideraciones |
| --- | --- | --- |
| Entrada local/LAN y balanceo | Recibir tráfico del usuario y distribuirlo. | Publicar solo la entrada necesaria y aislar procesamiento/datos dentro del laboratorio. |
| Interfaz web | Consultar cursos, registrar matrículas y mostrar resultados. | Interfaz pequeña; no reconstruir un LMS completo. |
| Servicio de matrículas | Validar y registrar operaciones. | Propuesta inicial: 2 réplicas sin estado, con recursos declarados. La cantidad no es una exigencia fija de la guía. |
| Servicio de reportes | Exponer resultados agregados. | Separar consulta de resultados y ejecución del trabajo distribuido. |
| PostgreSQL | Persistencia transaccional del prototipo. | Cursos, alumnos y matrículas implementados; integridad, respaldo y restauración a otra base local comprobados. |
| Archivos de datos | Conservar datasets, exportaciones y resultados. | Carpetas/volúmenes compartidos locales, definidos según los hosts elegidos y respaldados en el repositorio. |
| Spark Master + 2 Workers | Distribuir el análisis de matrículas y actividad. | Mostrar un trabajo distribuido, sus tareas y su DAG, no solo procesos encendidos. |
| Prometheus y exportadores | Recolectar y almacenar métricas temporales. | Incluir métricas del host y de solicitudes de la aplicación. |
| Grafana | Visualizar métricas y comportamiento de pruebas. | CPU, RAM, latencia y disponibilidad como mínimo. |
| Kubernetes local | Orquestación, réplicas y recuperación. | Elegir distribución según recursos, distribuir cargas y reservar margen para pruebas. |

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
    Spark --> Resultados[Resultados analiticos]
    Resultados --> Reportes[Servicio de reportes]
    Web --> Reportes
    Matriculas -. metricas .-> Prometheus[Prometheus TSDB]
    Nodos[Metricas de nodos y servicios] -. metricas .-> Prometheus
    Prometheus --> Grafana[Dashboards Grafana]
```

Los componentes internos se colocarán en redes del laboratorio con aislamiento verificado. Son redes locales; no se presentan como subredes cloud de un proveedor. El diagrama muestra el objetivo lógico, no componentes que ya estén implementados ni una máquina exclusiva para cada servicio.

## Integración local pendiente

Se descarta el aprovisionamiento de proveedores y la contratación de hosting. API, interfaz, PostgreSQL, Kubernetes, Spark, Prometheus y Grafana se ejecutarán sobre los equipos locales disponibles. GitHub conserva su función de sincronización de archivos, no de ejecución del sistema.

La PC revisada tiene aproximadamente 7.8 GiB RAM. Medir recursos antes de elegir distribución, número de nodos y perfiles. Si hace falta capacidad adicional, evaluar PC y laptop en LAN local, manteniendo una sola fuente de datos de negocio y procedimientos de persistencia/recuperación definidos. No hay capacidad ni topología multihost ya verificadas.

Los Workers de Spark pueden ser procesos/contenedores sobre los nodos locales. Varios nodos contenedorizados en una PC comparten el fallo físico del host; una prueba de pérdida de réplica no demuestra continuidad ante la pérdida de esa PC.

La guía original pide un prototipo híbrido/cloud. Este laboratorio es la adaptación elegida por el usuario; la conformidad académica de ese cambio no está confirmada. La comparación económica con nube será documental.

## Pruebas previstas

1. Comprobar el flujo completo de matrícula y consulta.
2. Procesar el dataset y validar los resultados contra valores de referencia conocidos.
3. Mostrar métricas y aplicar carga controlada para evaluar escalabilidad.
4. Eliminar una réplica del servicio y registrar recuperación automática y solicitudes atendidas.
5. Evaluar una caída de nodo solo cuando la distribución, la capacidad y la persistencia permitan probarla de forma válida.

La persistencia de un disco no demuestra por sí sola alta disponibilidad de la base de datos. Si el prototipo conserva puntos únicos de fallo, deben quedar identificados en el informe y no presentarse como capacidades implementadas.

## Portabilidad de datos

Los archivos y el código viven en este repositorio. `scripts/base_datos.py` exporta PostgreSQL a `datos/respaldos/`, conserva versiones y registra el último SQL con SHA-256. El cierre de sesión de Git actualiza ese respaldo. El arranque en un equipo sin volumen restaura la copia versionada antes de iniciar la API.

Se verificó la restauración de cursos, alumnos, matrículas, registro de migraciones y secuencias en otra base local, no en la laptop. La prueba real entre ambos equipos sigue pendiente. Los logs se escriben por bind mount en `datos/logs/` para conservarlos también en Git.

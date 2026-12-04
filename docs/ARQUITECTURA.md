# Arquitectura propuesta

Estado: arquitectura objetivo del proyecto; segunda etapa local implementada. El proveedor cloud y su dimensionamiento siguen pendientes. La configuración ejecutada se registra en [Configuración](CONFIGURACION.md).

## Base local implementada

Docker Compose inicia FastAPI y PostgreSQL en un solo equipo. La API publica `127.0.0.1:8010`, consulta cursos, registra/consulta alumnos y matrículas y escribe logs en el repositorio. PostgreSQL usa red interna y volumen persistente; sus datos se exportan a SQL versionados. No hay todavía interfaz, réplicas, Kubernetes, Spark, reportes, dashboards ni nube.

Relaciones implementadas: `alumnos (1) -> (N) matriculas (N) <- (1) cursos`. El correo normalizado de alumno y el par alumno/curso tienen restricciones únicas. Se valida actividad de ambas referencias dentro de la transacción de matrícula. Una migración versionada añade estas entidades a los volúmenes existentes sin reinicializar el catálogo.

## Componentes

| Componente | Responsabilidad | Consideraciones |
| --- | --- | --- |
| Entrada pública y balanceo | Recibir tráfico del usuario y distribuirlo. | Mantener procesamiento y datos en la parte privada. |
| Interfaz web | Consultar cursos, registrar matrículas y mostrar resultados. | Interfaz pequeña; no reconstruir un LMS completo. |
| Servicio de matrículas | Validar y registrar operaciones. | Propuesta inicial: 2 réplicas sin estado, con recursos declarados. La cantidad no es una exigencia fija de la guía. |
| Servicio de reportes | Exponer resultados agregados. | Separar consulta de resultados y ejecución del trabajo distribuido. |
| PostgreSQL | Persistencia transaccional del prototipo. | Cursos, alumnos y matrículas implementados; integridad, respaldo y restauración a otra base local comprobados. |
| Archivos de datos | Conservar datasets, exportaciones y resultados. | Seleccionar almacenamiento de objetos o mecanismo compartido según despliegue. |
| Spark Master + 2 Workers | Distribuir el análisis de matrículas y actividad. | Mostrar un trabajo distribuido, sus tareas y su DAG, no solo procesos encendidos. |
| Prometheus y exportadores | Recolectar y almacenar métricas temporales. | Incluir métricas del host y de solicitudes de la aplicación. |
| Grafana | Visualizar métricas y comportamiento de pruebas. | CPU, RAM, latencia y disponibilidad como mínimo. |
| Kubernetes | Orquestación, réplicas y recuperación. | Distribuir cargas y reservar capacidad para las pruebas. |

## Flujo de datos propuesto

```mermaid
flowchart TD
    Usuario[Usuario de prueba] --> Entrada[Entrada publica y balanceo]
    Entrada --> Web[Interfaz web]
    Web --> Matriculas[Servicio de matriculas con replicas]
    Matriculas --> BD[Base de datos persistente]
    BD --> Exportacion[Exportacion consistente de datos]
    Historico[Dataset historico de prueba] --> Archivos[Archivos compartidos u objetos]
    Exportacion --> Archivos
    Archivos --> Spark[Spark Master y 2 Workers]
    Spark --> Resultados[Resultados analiticos]
    Resultados --> Reportes[Servicio de reportes]
    Web --> Reportes
    Matriculas -. metricas .-> Prometheus[Prometheus TSDB]
    Nodos[Metricas de nodos y servicios] -. metricas .-> Prometheus
    Prometheus --> Grafana[Dashboards Grafana]
```

Los componentes internos se colocarán en redes privadas o con aislamiento equivalente según la nube elegida. El diagrama muestra funciones lógicas; no representa todavía la topología implementada ni una máquina exclusiva por cada componente.

## Despliegue pendiente

Se evaluarán cuentas y créditos antes de elegir proveedor. Las opciones discutidas fueron máquinas virtuales con Kubernetes ligero o Kubernetes administrado en una nube pública. Ninguna está contratada ni creada.

El desarrollo local precederá al despliegue. Los Workers de Spark no equivalen necesariamente a máquinas virtuales adicionales: son parte del sistema de procesamiento y pueden ejecutarse en contenedores sobre los nodos del clúster.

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

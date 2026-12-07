# Arquitectura propuesta

Estado: arquitectura objetivo local en esta única PC, por decisión del usuario del 2026-12-07; tercera etapa implementada con interfaz web y API. El dimensionamiento de la pila local sigue pendiente. Ver [Configuración](CONFIGURACION.md) y [Plan completo](PLAN_DE_TRABAJO.md).

## Base local implementada

Docker Compose inicia FastAPI y PostgreSQL en un solo equipo. FastAPI publica `127.0.0.1:8010`, sirve las pantallas HTML/CSS/JavaScript en `/`, recursos en `/assets/`, consulta cursos, registra/consulta alumnos y matrículas y escribe logs en el repositorio. La interfaz consulta la API del mismo origen; no añade un servidor o puerto. PostgreSQL usa red interna y volumen persistente; sus datos se exportan a SQL versionados. No hay todavía réplicas, Kubernetes, Spark, reportes, dashboards ni nube.

Relaciones implementadas: `alumnos (1) -> (N) matriculas (N) <- (1) cursos`. El correo normalizado de alumno y el par alumno/curso tienen restricciones únicas. Se valida actividad de ambas referencias dentro de la transacción de matrícula. Una migración versionada añade estas entidades a los volúmenes existentes sin reinicializar el catálogo.

## Componentes

| Componente | Responsabilidad | Consideraciones |
| --- | --- | --- |
| Entrada localhost y balanceo | Recibir tráfico del usuario y distribuirlo. | Publicar solo la entrada necesaria en esta PC y aislar procesamiento/datos dentro del laboratorio. |
| Interfaz web | Consultar cursos, registrar alumnos/matrículas y mostrar registros. | Implementada con HTML/CSS/JavaScript locales. Resultados de Spark pendientes; no reconstruir un LMS completo. |
| Servicio de matrículas | Validar y registrar operaciones. | Propuesta inicial: 2 réplicas sin estado, con recursos declarados. La cantidad no es una exigencia fija de la guía. |
| Servicio de reportes | Exponer resultados agregados. | Separar consulta de resultados y ejecución del trabajo distribuido. |
| PostgreSQL | Persistencia transaccional del prototipo. | Cursos, alumnos y matrículas implementados; integridad, respaldo y restauración a otra base local comprobados. |
| Archivos de datos | Conservar datasets, exportaciones y resultados. | Carpetas/volúmenes de esta PC compartidos entre contenedores y respaldados en el repositorio. |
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

API, interfaz, PostgreSQL, Kubernetes, Spark, Prometheus y Grafana se ejecutarán en esta única PC. GitHub conserva archivos e historial. El aprovisionamiento de proveedores y la contratación de hosting quedan fuera del alcance.

La medición del paso 4 confirmó 7.83 GiB RAM física y 3.74 GiB visibles en Docker, con aproximadamente 536–551 MiB libres en Windows durante las muestras. Se usarán ensayos secuenciales y se medirá antes de elegir distribución/nodos; no se ha verificado capacidad suficiente para toda la pila simultánea. La topología tendrá un solo host físico y una única fuente de datos de negocio. Ver [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md).

Los Workers de Spark pueden ser procesos/contenedores sobre los nodos locales. Varios nodos contenedorizados en una PC comparten el fallo físico del host; una prueba de pérdida de réplica no demuestra continuidad ante la pérdida de esa PC.

La guía original pide un prototipo híbrido/cloud. Este laboratorio es la adaptación elegida por el usuario; la conformidad académica de ese cambio no está confirmada. La comparación económica con nube será documental.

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

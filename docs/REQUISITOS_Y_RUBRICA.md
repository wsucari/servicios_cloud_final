# Requisitos de la guía y rúbrica

Fuente principal: [Guía y especificaciones del proyecto final](../Proyecto_Final_Indicaciones.pdf). Las tecnologías y funciones propuestas para INUDI están separadas en [Especificaciones](ESPECIFICACIONES.md) y [Arquitectura](ARQUITECTURA.md).

## Matriz de cumplimiento

Estado: segunda etapa local implementada: catálogo, alumnos, matrículas e integridad. Hay avances parciales de contenedores, persistencia y repositorio; los módulos finales cloud/distribuidos siguen pendientes. Una explicación o un diagrama no sustituye la ejecución solicitada.

| ID | Requisito de la guía | Evidencia que debe prepararse | Estado |
| --- | --- | --- | --- |
| R01 | Topología cloud con subredes públicas y privadas | Diagrama, configuración y pruebas de comunicación/aislamiento. | Pendiente |
| R02 | Justificar modelo público/híbrido, servicios IaaS/PaaS/CaaS y almacenamiento | Decisiones técnicas que relacionen cada servicio con el caso y sus datos. | Pendiente |
| R03 | Contenedores Docker con cuotas explícitas de CPU, RAM, almacenamiento y red | API y PostgreSQL locales con CPU/RAM declaradas; faltan controles y evidencias completas del módulo. | Parcial |
| R04 | Orquestación multicontenedor, Deployments, réplicas y balanceo | YAML o equivalente, estado del clúster y solicitudes atendidas por las réplicas. | Pendiente |
| R05 | Clúster de procesamiento distribuido para transacciones o logs | Dataset, script, ejecución distribuida y resultados. La ruta propuesta es Spark Master + 2 Workers. | Pendiente |
| R06 | Evidenciar ejecución, DAG y cómputo in-memory | `spark-submit`, interfaz del trabajo, etapas/tareas, plan físico y uso de memoria según la implementación. | Pendiente |
| R07 | Monitoreo mediante TSDB y dashboards de CPU, RAM, latencia y disponibilidad | Configuraciones y capturas de métricas reales del prototipo. | Pendiente |
| R08 | Políticas de escalabilidad y demostración de escalado | Política elegida, carga aplicada y registro de adaptación de recursos. | Pendiente |
| R09 | Fallo controlado de Worker o réplica con recuperación automática | Secuencia antes/durante/después, comandos, métricas y tiempo de recuperación. | Pendiente |
| R10 | Dimensionar data center: red, energía/UPS, climatización, cómputo y almacenamiento | Cálculos, supuestos, capacidades, equipos y esquema físico. | Pendiente |
| R11 | Comparación técnica y económica de solución física y nube | Matriz con capacidades comparables, costos, periodo y fuentes de estimación. | Pendiente |
| R12 | Informe técnico completo | PDF o DOCX con la estructura indicada en [Índice del informe](INDICE_INFORME.md). | Pendiente |
| R13 | Repositorio o comprimido con código, infraestructura, monitoreo y dataset | API de cursos/alumnos/matrículas, migración, pruebas, respaldos y configuración versionados; faltan los demás módulos y dataset final. | Parcial |
| R14 | Presentación ejecutiva y sustentación | Máximo 10 diapositivas de alto contraste, demo en vivo con fallo y preguntas individuales. | Pendiente |

## Puntajes

| Criterio | Puntaje máximo |
| --- | ---: |
| Arquitectura cloud y redes virtuales | 4 |
| Contenedores y procesamiento distribuido | 5 |
| Resiliencia, escalabilidad y monitoreo | 4 |
| Diseño de data center empresarial | 3 |
| Informe técnico y sustentación oral | 4 |
| Total | 20 |

El proyecto equivale al 40 % del promedio final. Es grupal, de 3 a 4 integrantes, y se entrega antes del inicio de la sesión 35 de la semana 18. La guía no proporciona una fecha calendario.

## Interpretación del alcance

- La guía permite Kubernetes o plataforma equivalente. La propuesta actual es usar Kubernetes.
- Menciona Spark y Hadoop/HDFS como alternativas, pero solicita evidencias concretas de Spark. Se propone Spark para seguir directamente esa evidencia y el laboratorio de semana 6.
- No exige un número fijo de registros, un proveedor cloud específico ni un framework web determinado.
- No establece que todos los patrones, productos o ejercicios del curso deban implementarse.
- La caída de una réplica y la caída de un nodo completo son ensayos distintos. Debe indicarse cuál se demuestra; no atribuir a uno resultados que no se probaron.
- Los laboratorios locales sirven para desarrollar. La aceptación de una entrega completamente local no está confirmada por la guía, que pide un prototipo híbrido/cloud.

## Material de apoyo revisado

| Tema | Material del curso |
| --- | --- |
| Modelos cloud, distribución, virtualización y almacenamiento | Semanas 1 a 3. |
| Docker y recursos de contenedores | Semana 4, sesiones 1 y 2. |
| Kubernetes y réplicas | Semana 5; hay dos versiones del material de sesión 2. |
| Spark, PySpark y laboratorio Master + 2 Workers | Semana 6. |
| Redes virtuales y aislamiento | Semana 7. |
| Máquinas virtuales y dimensionamiento | Semana 8. |
| Infraestructura como código | Semana 9. |
| Prometheus, TSDB y Grafana | Semana 10, archivo llamado `S010_s1 - Material.pdf`. |
| Elasticidad y planificación de recursos | Semanas 11 y 12. |
| Arquitectura, patrones y tolerancia a fallos | Semanas 13 a 15. |
| Data center, energía y climatización | Semana 16. |

Los PDF de semanas 17 y 18 son marcadores de contenido en elaboración. La carpeta incluye además el protocolo de seguridad de laboratorios y una copia idéntica de la guía final. El material recibido son PDF; no contiene los repositorios de práctica mencionados en algunas diapositivas.

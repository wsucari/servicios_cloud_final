# Requisitos de la guía y rúbrica

Fuente principal: [Guía y especificaciones del proyecto final](../Proyecto_Final_Indicaciones.pdf). Las tecnologías y funciones propuestas para INUDI están separadas en [Especificaciones](ESPECIFICACIONES.md) y [Arquitectura](ARQUITECTURA.md).

## Matriz de cumplimiento

Estado: pasos 0 a 8 probados en su alcance; cuotas y capturas reales verificadas. Paso 9 documental preparado, sin infraestructura empresarial instalada. Informe PDF de 48 páginas incorporado y revisado; [presentación Canva de diez diapositivas preparada y revisada](PRESENTACION_CANVA.md). La aceptación académica de la adaptación local sigue sin comprobarse.

## Adaptación acordada el 2026-12-07

El paso 5 añadió [Kubernetes probado](../evidencias/kubernetes/verificacion-actual.json): dos réplicas, balanceo 18/12 en 30 consultas, políticas de red, sondas y reposición automática de un pod, con datos/SQL conservados. Se midieron [recursos](../evidencias/kubernetes/recursos.json). Esto cubre R04; posteriormente el [paso 8](PRUEBAS_CARGA_Y_RECUPERACION.md) comprobó carga, escalado y fallo con métricas para R08/R09.

El paso 4 comprobó [recursos](../evidencias/local/etapa-04-recursos.json), aislamiento y [recuperación manual en contenedores/volumen nuevos](../evidencias/local/etapa-04-recuperacion.json). Se conservó intacto el principal. No completa R09 de recuperación automática ni demuestra que la pila futura quepa simultáneamente; ver [alcance y límites del ensayo](RECURSOS_Y_RECUPERACION_LOCAL.md).

El usuario decidió ejecutar todo el sistema en esta única PC. No habrá despliegue ni contratación cloud. Se mantiene GitHub para versionar todos los archivos y se conserva la guía original sin modificaciones.

La aclaración de una sola PC queda registrada en D024; ver [revisión documental y del respaldo existente](../evidencias/local/revision-pc-unica-2026-12-07.txt). Esta revisión no ejecuta nuevamente pruebas funcionales ni completa módulos pendientes.

La guía pide un prototipo híbrido/cloud; la aceptación académica de reemplazarlo por un laboratorio local no está comprobada. Esa diferencia debe declararse en informe y sustentación. El plan local continúa por instrucción del usuario, sin presentar esa adaptación como conformidad docente.

| Exigencia original | Trabajo adoptado | Límite que se debe declarar |
| --- | --- | --- |
| Despliegue híbrido/cloud | Laboratorio ejecutado únicamente en esta PC. | No se demuestra despliegue en un proveedor ni una nube híbrida real. |
| Subredes públicas/privadas | Redes del laboratorio, entrada controlada y aislamiento de servicios/datos. | Una red Docker o una política Kubernetes no es una VPC de proveedor. |
| Modelos de despliegue/servicio | Explicación conceptual y justificación del laboratorio local. | No se presentan IaaS/PaaS contratados como servicios ejecutados. |
| Comparativa física frente a nube | Dimensionamiento y comparación técnica/económica teóricos. | No requiere activar cuentas ni desplegar recursos externos. |
| Orquestación, Spark, métricas y resiliencia | Implementación y pruebas reales en local. | Sus resultados no demuestran tolerancia a la pérdida física de un host si todo corre en él. |

La matriz siguiente mantiene los requisitos originales y diferencia las brechas de alcance del trabajo local pendiente.

| ID | Requisito de la guía | Evidencia que debe prepararse | Estado |
| --- | --- | --- | --- |
| R01 | Topología cloud con subredes públicas y privadas | Aislamiento local comprobado: API accede a PostgreSQL y sonda en entrada no; no se implementará una VPC de proveedor. | Brecha de alcance cloud; aislamiento local probado |
| R02 | Justificar modelo público/híbrido, servicios IaaS/PaaS/CaaS y almacenamiento | [Comparación de modelos IaaS, objetos y contenedores autogestionados](COMPARACION_TECNICA_Y_ECONOMICA.md); sin servicios cloud contratados. | Justificación conceptual documentada; brecha de despliegue cloud conservada |
| R03 | Contenedores Docker con cuotas explícitas de CPU, RAM, almacenamiento y red | CPU/RAM/PIDs y almacenamiento efímero inspeccionados; [discos ext4 de capacidad fija y TBF/IFB](CUOTAS_DISCO_Y_RED.md), ENOSPC aislado y 8 MiB por sentido a 4.79 Mb/s. | Implementado y probado para datos/servicios locales; límites del runtime declarados |
| R04 | Orquestación multicontenedor, Deployments, réplicas y balanceo | Deployment de dos API, Service/NodePort, namespace/ResourceQuota, sondas/políticas y 30 solicitudes repartidas 18/12; estados y pruebas conservados. | Probado en laboratorio local de un nodo |
| R05 | Clúster de procesamiento distribuido para transacciones o logs | [Dos Workers con 240/159 tareas](ANALITICA_Y_REPORTES.md); corte operativo y carga generada separados; resultados iguales a referencia y reporte API/UI. | Probado en esta PC |
| R06 | Evidenciar ejecución, DAG en interfaz de telemetría y cómputo in-memory | [REST, eventos, DAG y recursos](../evidencias/analitica/ejecucion-actual.json): 68 etapas enviadas, 32 trabajos, 32 particiones en caché MEMORY_ONLY, 4 685 086 bytes y cero caché en disco; planes/linaje guardados. | Ejecución/caché y [DAG real en Spark History revisado](../evidencias/capturas/spark/03-dag.png) |
| R07 | Monitoreo mediante TSDB y dashboards de CPU, RAM, latencia y disponibilidad | [Seis objetivos y diez paneles](MONITOREO_LOCAL.md); CPU/RAM por réplica, p95, sonda, consulta Grafana y restauración histórica iguales. | Probado por API y [diez paneles revisados visualmente](../evidencias/capturas/README.md) |
| R08 | Políticas de escalabilidad y demostración de escalado | [Controlador Prometheus 2→3→2](PRUEBAS_CARGA_Y_RECUPERACION.md), umbrales previos, recursos y métricas; no HPA, activo solo durante su ejecución. | Probado en esta PC; política acotada |
| R09 | Fallo controlado de Worker o réplica con recuperación automática | [Pod eliminado y recuperado en 16.668 s](../evidencias/carga/resultado-actual.json), con 200 lecturas HTTP 200 durante la recuperación; snapshot intacto, SQL restaurado y métricas conservadas. | Probado para pod en un host; no pérdida física ni Worker Spark |
| R10 | Dimensionar data center: red, energía/UPS, climatización, cómputo y almacenamiento | [Diseño físico](DISENO_DATA_CENTER.md), [cálculos reproducibles](../datos/diseno/dimensionamiento.json), capacidad normal/N+1, rack/red y energía/UPS/frío; [revisión](../evidencias/diseno/revision-final.json). | Diseño documental preparado; cotizaciones y validación física pendientes |
| R11 | Comparación técnica y económica de solución física y nube | [Matriz técnica y económica](COMPARACION_TECNICA_Y_ECONOMICA.md), [36 flujos y sensibilidad](../datos/diseno/comparacion.json), [fuentes/precios](FUENTES_DISENO.md); sin despliegue externo. | Comparación documental preparada; diferencias de dominio de fallo y estimaciones declaradas |
| R12 | Informe técnico completo | [PDF de 48 páginas](<../entregables/informe/Informe - Proyecto Final.pdf>), cinco capítulos, referencias, anexos y 18 figuras. [Revisión interna](REVISION_ENTREGABLES.md). | Incorporado y revisado; observaciones de portada/maquetación registradas |
| R13 | Repositorio o comprimido con código, infraestructura, monitoreo y dataset | Código, configuración, datos, SQL, seis discos, TSDB/WAL/SQLite, PDF, evidencias, temporales y referencias Docker descargables con los Dockerfile de API/cuotas. Las capas completas de contenedores se exceptúan por decisión explícita del usuario; los datos se incluyen íntegros. [Arranque documentado](LEVANTAR_DESDE_CLON.md) y [restauración desde clon sin capas Docker](../evidencias/portabilidad/clon-descargable.json). | Paquete completo comprobado en esta PC; conservar requisitos de Windows/Docker y límites del ensayo |
| R14 | Presentación ejecutiva y sustentación | [Presentación Canva](PRESENTACION_CANVA.md): diez diapositivas y ocho imágenes, [PDF](<../entregables/presentacion/Diapositivas - Proyecto Final.pdf>) y [revisión](../evidencias/presentacion-canva/revision.json). La guía original incluye exposición y preguntas; no se acredita su realización desde una tarea de creación de diapositivas. | Presentación preparada y revisada; alcance original conservado |

## Puntajes

| Criterio | Puntaje máximo |
| --- | ---: |
| Arquitectura cloud y redes virtuales | 4 |
| Contenedores y procesamiento distribuido | 5 |
| Resiliencia, escalabilidad y monitoreo | 4 |
| Diseño de data center empresarial | 3 |
| Informe técnico y sustentación oral | 4 |
| Total | 20 |

El proyecto equivale al 40 % del promedio final. Las condiciones originales se conservan en la guía, sin convertir detalles administrativos en tareas del sistema o del informe.

## Interpretación del alcance

- La guía permite Kubernetes o plataforma equivalente. La propuesta actual es usar Kubernetes.
- Menciona Spark y Hadoop/HDFS como alternativas, pero solicita evidencias concretas de Spark. Se propone Spark para seguir directamente esa evidencia y el laboratorio de semana 6.
- No exige un número fijo de registros, un proveedor cloud específico ni un framework web determinado.
- No establece que todos los patrones, productos o ejercicios del curso deban implementarse.
- La caída de una réplica y la caída de un nodo completo son ensayos distintos. Debe indicarse cuál se demuestra; no atribuir a uno resultados que no se probaron.
- El laboratorio será la ejecución final elegida por el usuario. Su equivalencia académica con el prototipo híbrido/cloud no está confirmada por la guía; debe declararse como adaptación.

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

## Resultado de revisión previa

[Auditoría y pendientes concretos](REVISION_PREVIA_AL_INFORME.md). La guía original fue contrastada en sus cuatro páginas; R06 se completa con la interfaz real de Spark History; R03 se complementa con capacidad ext4 y velocidad TBF efectivas, verificadas en esta PC. La API corregida y las diez consultas del panel respondieron, sin cambios de filas/secuencias. Es posible redactar con salvedades; no se declara cumplimiento íntegro, nota esperada ni entrega terminada.

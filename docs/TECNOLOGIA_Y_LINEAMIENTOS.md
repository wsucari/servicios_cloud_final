# Tecnología y lineamientos de implementación

Fecha de decisión: 2026-12-04, America/Lima. Corresponde al inicio local solicitado por el usuario.

Actualización 2026-12-07: todos los componentes se ejecutarán en esta única PC; se descarta el despliegue en proveedores cloud y hosting externo. GitHub sigue sirviendo para versionar todos los archivos. El [plan vigente](PLAN_DE_TRABAJO.md) reemplaza las antiguas tareas de elegir proveedor/créditos y de utilizar otro equipo.

## Qué fija la guía

La [guía del proyecto](../Proyecto_Final_Indicaciones.pdf) no obliga a usar Python, PHP, Java, Node.js, React ni un framework web específico. Tampoco exige reconstruir una plataforma educativa completa.

Sí exige integrar contenedores Docker con recursos definidos, orquestación con réplicas y balanceo, procesamiento distribuido, redes segmentadas, monitoreo con TSDB y dashboards, escalabilidad, recuperación automática y el diseño/comparación de infraestructura física frente a nube. La ruta elegida debe permitir demostrar esos requisitos.

La guía también pide despliegue híbrido/cloud. La elección actual de laboratorio local es una adaptación del usuario, no una aceptación docente comprobada. Se documentará esa diferencia sin alterar el PDF original.

## Tecnología elegida para avanzar

| Parte | Elección | Motivo |
| --- | --- | --- |
| API | Python 3.11 y FastAPI | Validación de datos y contrato documentado internamente, sin Swagger/OpenAPI público; mismo lenguaje para PySpark. |
| Base de datos | PostgreSQL 16 | Datos relacionales, restricciones y exportación/restauración mediante herramientas del motor. |
| Interfaz del sistema | HTML, CSS y JavaScript | Implementada en etapa 3; recursos locales servidos por FastAPI, sin compilación ni nuevas dependencias. |
| Entorno local | Docker Compose | Conserva PostgreSQL y el modo alternativo de API única; Kubernetes utiliza la misma base principal. |
| Orquestación local | K3s 1.37.3+k3s1 mediante k3d 5.9.0 | Un nodo y dos réplicas probados; PostgreSQL principal conservado en Compose. |
| Procesamiento | Spark/PySpark Standalone | Master/dos Workers/driver probados en el paso 6; cálculo por turnos con API/Kubernetes pausados, reportes persistidos y recursos medidos. |
| Monitoreo | Prometheus/Grafana/Blackbox | Paso 7 probado por API y recursos medidos; inspección visual/capturas pendientes. |

Estas son decisiones de implementación del proyecto, no marcas impuestas por el docente. Se pueden revisar y registrar como nuevas decisiones si el usuario cambia la tecnología.

## Etapas locales

La primera etapa creó la API, conexión, catálogo ficticio y respaldo/restauración. La segunda implementó alumnos, matrículas y protección de duplicados. La tercera añadió las [pantallas locales](INTERFAZ_LOCAL.md), probadas desde navegador. Los contratos y ejemplos actuales están en [API local](API_LOCAL.md).

El paso 5 incorporó [Kubernetes probado](KUBERNETES_LOCAL.md): réplicas, balanceo, sondas/políticas, sustitución de pod y ciclo de cierre/inicio. No se habilitó Kubernetes global de Docker Desktop ni se modificó el Minikube existente.

El paso 4 midió 7.83 GiB RAM física, 12 procesadores lógicos y 3.74 GiB visibles en Docker. Se comprobaron cuotas, red y recuperación en un volumen independiente; ver [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md). Se trabaja por etapas y con modos secuenciales; la pila integrada de Kubernetes, Spark y monitoreo sigue pendiente de ejecución y dimensionamiento.

El puerto 8000 ya estaba ocupado por otro proceso. La API se publica en `127.0.0.1:8010`, sin detener ni modificar ese otro servicio.

## Criterios de implementación

1. Mantener el sistema dentro de `sistema/` y la configuración/infraestructura dentro de este mismo repositorio.
2. Usar datos académicos ficticios y un entorno independiente de la plataforma real de INUDI.
3. Fijar dependencias y referencias de imágenes, y documentar sus versiones verificadas.
4. Registrar avances reales por etapas, sin marcar como terminado todo el proyecto por tener la API encendida.
5. Exportar la base de datos antes de sincronizar y probar su restauración. Versionar también SQL, configuración de desarrollo y logs.
6. Construir por etapas: catálogo; alumnos/matrículas; interfaz; orquestación/procesamiento/monitoreo locales. Catálogo, alumnos/matrículas e interfaz ya están implementados.
7. Conservar todas las anotaciones, evidencias y temporales, sin crear `.gitignore`.

## Referencias técnicas consultadas

- [FastAPI](https://fastapi.tiangolo.com/).
- [FastAPI en contenedores](https://fastapi.tiangolo.com/deployment/docker/).
- [Docker Compose: dependencias y healthchecks](https://docs.docker.com/compose/how-tos/startup-order/).
- [Imagen oficial de PostgreSQL](https://hub.docker.com/_/postgres).

Los enlaces técnicos explican las herramientas. Los requisitos académicos se obtienen de la guía local.

Actualización paso 7: [Prometheus/Grafana/Blackbox](MONITOREO_LOCAL.md) implementados y probados por API, con aplicación y seguimiento medidos conjuntamente. Spark sigue por turnos; carga/escalado/fallo integrados pendientes. Inspección visual del panel no realizada por la limitación de acceso al navegador.

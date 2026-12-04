# Registro de configuración

Estado: planificación. No hay servicios instalados, comandos de arranque de aplicación ni recursos cloud creados por esta etapa.

## Configuración conocida

| Elemento | Valor o estado |
| --- | --- |
| Repositorio | `https://github.com/wsucari/servicios_cloud_final.git` |
| Rama de trabajo actual | `main` |
| Fechas del proyecto | Registrar con zona `America/Lima`. |
| Contexto empresarial | Prototipo académico de matrículas y análisis de actividad inspirado en INUDI Perú. |
| Datos | Simulados y reproducibles. |
| Directorio del futuro sistema | `sistema/`. |
| Infraestructura | `infraestructura/`. |
| Datasets y resultados | `datos/datasets/`. |
| Respaldos portables | `datos/respaldos/`. |
| Temporales | `tmp/`; se conservan y se versionan. |

## Tecnologías propuestas, todavía no implementadas

| Capa | Propuesta | Falta definir |
| --- | --- | --- |
| Interfaz | Web pequeña | Tecnología, estructura y comandos. |
| API | Servicio de matrículas y consulta de reportes; Python es una opción | Framework, versiones y contratos. |
| Base de datos | PostgreSQL | Versión, esquema, acceso, configuración de desarrollo y respaldo/restauración. |
| Contenedores | Docker | Imágenes, etiquetas, Dockerfiles y cuotas. |
| Orquestación | Kubernetes | Distribución, nodos, manifiestos y almacenamiento. |
| Procesamiento | Spark y PySpark, ruta Master + 2 Workers | Versión, cuotas, particiones, entrada/salida y modo de ejecución. |
| Métricas | Prometheus y exportadores | Versiones, objetivos, consultas y retención. |
| Dashboards | Grafana | Versión, fuente de datos, paneles y acceso. |
| Nube | Sin elegir | Cuenta, elegibilidad de créditos, región, cuotas, costos y red. |
| Aprovisionamiento | Archivos declarativos versionados | Evaluar Terraform u otra herramienta; Terraform no es obligación explícita de la guía. |

## Parámetros que deben anotarse al implementar

- Versiones exactas de runtimes, dependencias, imágenes y herramientas.
- Comandos para instalar, construir, iniciar, detener y verificar cada componente.
- Puertos internos, entradas públicas, rutas, DNS y reglas de acceso.
- Cuotas y reservas de CPU, RAM, almacenamiento y red; mecanismo usado para aplicarlas.
- Ubicación lógica de los datos, volúmenes, objetos y resultados.
- Cadena de conexión de desarrollo portable, con credenciales de prueba cuando corresponda.
- Semilla, cantidad de registros, esquema y versión del dataset.
- Réplicas mínimas/máximas, métricas, umbrales y tiempos de escalado.
- Frecuencia y retención de métricas y procedimiento de acceso a interfaces de monitoreo.
- Fallo ensayado, objetivo de recuperación y recursos necesarios.
- Crédito disponible, vigencia, servicios elegibles y consumo comprobado. No suponer que una cuenta dispone de una oferta hasta verificarla.
- Cómo exportar, identificar, restaurar y validar la base de datos antes de cambiar de equipo.

## Reglas de portabilidad

Las configuraciones de desarrollo necesarias se guardarán en `config/` o en el componente correspondiente y se versionarán. Usar rutas relativas y variables de entorno. No depender de una unidad, un nombre de usuario o una carpeta particular de la PC.

Las credenciales reales de nube se obtendrán de mecanismos de autenticación del equipo autorizado. Documentar sus nombres y procedimiento de acceso, sin registrar el valor secreto en la documentación.

Los cambios de configuración deben enlazarse desde [Bitácora](BITACORA.md) y, si cambian una decisión de diseño, desde [Decisiones](DECISIONES.md).

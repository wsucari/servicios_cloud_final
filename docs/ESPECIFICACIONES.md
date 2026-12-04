# Especificaciones del prototipo INUDI

Estado: primera etapa local iniciada; catálogo y persistencia implementados. Matrículas, interfaz y módulos cloud pendientes. Fecha de registro: 2026-12-04, America/Lima.

## Caso empresarial

Una plataforma de cursos debe conservar la matrícula y el acceso a información académica durante campañas de alta demanda. Se simulará que una arquitectura centralizada encuentra dificultades para atender solicitudes y procesar sus registros históricos.

El prototipo se inspira en INUDI Perú como contexto educativo. Los fallos y volúmenes del caso serán supuestos académicos documentados, no afirmaciones sobre incidentes de su plataforma real.

## Objetivo

Implementar un módulo acotado de matrículas y análisis de actividad sobre una arquitectura cloud segmentada, contenerizada, escalable y monitoreada, y demostrar recuperación automática ante un fallo controlado.

## Alcance funcional propuesto

| Código | Función | Resultado verificable |
| --- | --- | --- |
| F01 | Consultar cursos | Catálogo de cursos de prueba con identificador y nombre. |
| F02 | Registrar matrícula | Asociar un alumno de prueba con un curso y registrar fecha y estado. |
| F03 | Consultar matrículas | Listar y filtrar por curso, alumno, fecha o estado. |
| F04 | Evitar matrículas duplicadas | Una repetición de la misma solicitud no genera una matrícula adicional inválida. |
| F05 | Preparar datos históricos | Cargar o generar archivos reproducibles de matrículas y registros de actividad. |
| F06 | Procesar datos con Spark | Calcular matrículas por curso, actividad por horario y errores registrados. |
| F07 | Consultar resultados | Mostrar los resultados analíticos o hacerlos accesibles mediante un servicio. |
| F08 | Registrar actividad técnica | Producir logs de solicitudes, estados y tiempos para pruebas y análisis. |

Las pantallas iniciales propuestas son catálogo, registro/consulta de matrículas y reportes. La carga de datos históricos puede ser un script en lugar de una pantalla adicional.

## Alcance técnico obligatorio

La matriz completa está en [Requisitos y rúbrica](REQUISITOS_Y_RUBRICA.md). Deben integrarse red pública/privada, almacenamiento justificado, Docker, orquestación con réplicas, procesamiento distribuido real, métricas en una TSDB, dashboards, escalabilidad y recuperación automática.

La aplicación es el soporte para demostrar estas capacidades. Un formulario funcionando por sí solo no completa el proyecto.

## Datos propuestos

- Cursos: `curso_id`, `nombre`, `estado`.
- Alumnos ficticios: `alumno_id`, `nombre_prueba`.
- Matrículas: `matricula_id`, `alumno_id`, `curso_id`, `fecha`, `estado`.
- Actividad: `timestamp`, `servicio`, `operacion`, `curso_id`, `estado_http`, `latencia_ms`.
- Resultados analíticos: periodo analizado, métricas agregadas por curso y horario, y resumen de errores.

El catálogo ya usa los campos `id`, `codigo`, `nombre`, `descripcion` y `activo`, definidos en `infraestructura/local/postgres/001_catalogo.sql`. Las demás entidades, el tamaño del dataset distribuido y su semilla siguen pendientes. Registrar las versiones en [Configuración](CONFIGURACION.md).

## Avance funcional actual

- F01 implementado: `GET /api/v1/cursos`, con tres cursos ficticios persistidos en PostgreSQL.
- F08 iniciado: logs de solicitudes con timestamp UTC, ruta, método, estado HTTP y latencia. Las sondas periódicas se separan de la actividad académica.
- F02 a F07 siguen pendientes. El siguiente paso será alumnos y matrículas, con validación de duplicados.
- Todavía no hay interfaz web del sistema; `/docs` documenta la API.

## Límites del prototipo

- Utilizar datos de prueba y un entorno separado de la plataforma real.
- No incluir inicialmente pagos reales, facturación, alojamiento de videos, certificados ni un LMS completo.
- No conectar sistemas o bases de datos reales de INUDI como parte de esta planificación.
- La interfaz, el lenguaje y el proveedor son decisiones de implementación; la guía no impone una marca o un framework.
- El dimensionamiento empresarial del informe puede ser mayor que el prototipo, pero deben documentarse sus diferencias y correspondencia.

## Pendientes de definición

1. Completar los detalles del proceso de matrícula de la siguiente etapa.
2. Revisar capacidad de la laptop; PC revisada: aproximadamente 7.8 GiB RAM y 12 procesadores lógicos.
3. Elegir proveedor y comprobar créditos o presupuesto.
4. Fijar dataset, métricas de éxito y alcance del fallo controlado.
5. Definir integrantes y fecha calendario de entrega según la programación del curso.

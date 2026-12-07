# Especificaciones del prototipo INUDI

Estado: pantallas de cursos, alumnos y matrículas implementadas y paso 4 de recursos/red/recuperación local comprobado. Siguiente: Kubernetes local. Actualización: 2026-12-07, America/Lima; todos los componentes se ejecutarán en esta única PC.

## Caso empresarial

Una plataforma de cursos debe conservar la matrícula y el acceso a información académica durante campañas de alta demanda. Se simulará que una arquitectura centralizada encuentra dificultades para atender solicitudes y procesar sus registros históricos.

El prototipo se inspira en INUDI Perú como contexto educativo. Los fallos y volúmenes del caso serán supuestos académicos documentados, no afirmaciones sobre incidentes de su plataforma real.

## Objetivo

Implementar un módulo acotado de matrículas y análisis de actividad sobre un laboratorio local segmentado, contenerizado, escalable y monitoreado, y demostrar recuperación automática ante un fallo controlado. No se desplegará el sistema en proveedores cloud o hosting externo.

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

Las pantallas implementadas son catálogo de cursos, alumnos y registro/consulta de matrículas. Los reportes siguen pendientes de Spark. La carga de datos históricos puede ser un script en lugar de una pantalla adicional.

## Requisitos originales y adaptación acordada

La guía pide un prototipo híbrido/cloud con red pública/privada, almacenamiento justificado, Docker, orquestación con réplicas, procesamiento distribuido, TSDB/dashboards, escalabilidad y recuperación automática. La matriz original se conserva en [Requisitos y rúbrica](REQUISITOS_Y_RUBRICA.md).

Por instrucción del usuario del 2026-12-07, se implementarán los componentes en esta única PC. Los nodos y Workers serán procesos o contenedores locales. Las redes se describirán como redes del laboratorio, sin presentarlas como una VPC de proveedor. La aceptación académica de esta adaptación no está documentada. El cuadro físico/cloud se elaborará teóricamente, sin aprovisionamiento externo.

La aplicación es el soporte para demostrar estas capacidades. Un formulario funcionando por sí solo no completa el proyecto.

## Datos propuestos

- Cursos: `curso_id`, `nombre`, `estado`.
- Alumnos ficticios: `id`, `nombres`, `apellidos`, `email`, `fecha_registro`, `activo`.
- Matrículas: `matricula_id`, `alumno_id`, `curso_id`, `fecha`, `estado`.
- Actividad: `timestamp`, `servicio`, `operacion`, `curso_id`, `estado_http`, `latencia_ms`.
- Resultados analíticos: periodo analizado, métricas agregadas por curso y horario, y resumen de errores.

El catálogo usa `id`, `codigo`, `nombre`, `descripcion` y `activo`, definidos en `infraestructura/local/postgres/001_catalogo.sql`. La migración 002 añade alumnos y matrículas sin cambiar esos cursos. La matrícula guarda `id`, `alumno_id`, `curso_id`, `fecha` y `estado`. El dataset distribuido y su semilla siguen pendientes. Registrar versiones en [Configuración](CONFIGURACION.md).

## Avance funcional actual

- F01 implementado: `GET /api/v1/cursos`, con tres cursos ficticios persistidos en PostgreSQL.
- F08 iniciado: logs de solicitudes con timestamp UTC, ruta, método, estado HTTP y latencia. Las sondas periódicas se separan de la actividad académica.
- F02 implementado: registro de alumnos y matrícula en un curso existente y activo.
- F03 implementado: consultas por ID y filtros de alumno, curso, estado y fechas UTC; listas paginadas.
- F04 implementado: correo único normalizado y una matrícula por alumno/curso, protegidos también ante concurrencia por PostgreSQL.
- F05 tiene entradas de pruebas funcionales conservadas, pero el dataset masivo sigue pendiente. F06 y F07 siguen pendientes.
- Interfaz web implementada en `/`: catálogo con búsqueda, alta/consulta de alumnos, selección y registro de matrículas, filtros, paginación y mensajes de conflicto/disponibilidad. Fechas mostradas en Lima; filtros diarios UTC. Ver [Pantallas locales](INTERFAZ_LOCAL.md). `/docs` conserva la documentación técnica de la API.

## Reglas de la segunda etapa

- Un alumno se identifica por correo recortado y en minúsculas, validado antes de persistir. Nombres/apellidos se recortan y unifican espacios.
- El mismo nombre puede corresponder a personas diferentes; no se usa como clave única.
- Cada alumno puede tener una matrícula por curso. Repetir ese par devuelve 409; otro curso sí está permitido.
- Alumno y curso deben existir y estar activos. Referencias inexistentes devuelven 404 e inactivos devuelven 409.
- El estado implementado es `ACTIVA`. Cohortes, reingresos, anulación, edición y autenticación siguen fuera de esta etapa.
- Contrato y ejemplos: [API local](API_LOCAL.md).

## Límites del prototipo

- Utilizar datos de prueba y un entorno separado de la plataforma real.
- No incluir inicialmente pagos reales, facturación, alojamiento de videos, certificados ni un LMS completo.
- No conectar sistemas o bases de datos reales de INUDI como parte de esta planificación.
- La interfaz y el lenguaje son decisiones de implementación; la guía no impone un framework. Proveedores cloud, cuentas/créditos y hosting externo quedan fuera del alcance vigente.
- El dimensionamiento empresarial del informe puede ser mayor que el prototipo, pero deben documentarse sus diferencias y correspondencia.

## Pendientes de definición

1. Preparar el piloto Kubernetes local y medir su consumo antes de integrar los módulos pendientes.
2. Comprobar capacidad de la pila futura: medición actual 7.83 GiB físicos y 3.74 GiB en Docker, con memoria libre de Windows ajustada; ver [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md).
3. Elegir distribución Kubernetes local, nodos y cuotas con mediciones nuevas; modos normal/recuperación/reposo del sistema actual ya definidos y verificados.
4. Fijar dataset, métricas de éxito y alcance del fallo controlado.
5. Definir integrantes y fecha calendario de entrega según la programación del curso.

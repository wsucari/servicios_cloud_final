# Especificaciones del prototipo INUDI

Documento interno de alcance. Pasos 0 a 8: pantallas/API con dos réplicas Kubernetes, base principal conservada y analítica por lotes con reportes. El estado probado se detalla en [Analítica y reportes](ANALITICA_Y_REPORTES.md). Actualización: 2026-12-07, America/Lima; todo en esta única PC.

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

Las pantallas son catálogo de cursos, alumnos, registro/consulta de matrículas y reportes. El cálculo analítico se ejecuta mediante un script; la pantalla consulta el último corte, sin lanzar trabajos ni mezclar el escenario generado con operaciones registradas.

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

El catálogo usa `id`, `codigo`, `nombre`, `descripcion` y `activo`. La matrícula guarda `id`, `alumno_id`, `curso_id`, `fecha` y `estado`. La migración 003 sustituye etiquetas de preparación por nombres/códigos de dominio sin cambiar IDs; la 004 añade `analisis_ejecuciones` con corte y resultados JSONB. El dataset de carga tiene semilla 20261207, 100 000 matrículas y 200 000 solicitudes; se conserva separado del corte operativo en `datos/analitica/<ejecucion>/`. Configuración técnica en [Configuración](CONFIGURACION.md).

## Avance funcional actual

- F01 implementado: `GET /api/v1/cursos`, con tres cursos ficticios persistidos en PostgreSQL.
- F08 iniciado: logs de solicitudes con timestamp UTC, ruta, método, estado HTTP y latencia. Las sondas periódicas se separan de la actividad académica.
- F02 implementado: registro de alumnos y matrícula en un curso existente y activo.
- F03 implementado: consultas por ID y filtros de alumno, curso, estado y fechas UTC; listas paginadas.
- F04 implementado: correo único normalizado y una matrícula por alumno/curso, protegidos también ante concurrencia por PostgreSQL.
- F05: exportación de matrículas y logs registrados; escenario generado separado con manifiesto SHA-256 y referencia independiente Python.
- F06: PySpark con Master y dos Workers, ocho particiones y caché en memoria; agrupación por curso, hora Lima y errores HTTP, contrastada con la referencia.
- F07: `GET /api/v1/reportes` y vista `#reportes`; corte de información, métricas, distribución por curso, actividad horaria e incidencias.
- Interfaz web en `/`: búsqueda, alta/consulta, filtros, paginación y mensajes de conflicto/disponibilidad. Fechas Lima y filtros diarios UTC. Ver [Pantallas](INTERFAZ_LOCAL.md). Las notas internas y versiones no se publican: [regla de presentación](NORMAS_PRESENTACION.md).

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

1. Completar revisión visual/capturas de seguimiento; monitoreo ya está implementado y probado por API, con recursos medidos.
2. Comprobar capacidad de la pila futura: medición actual 7.83 GiB físicos y 3.74 GiB en Docker, con memoria libre de Windows ajustada; ver [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md).
3. Dimensionar la integración futura sobre el piloto K3s/k3d ya probado; modos Kubernetes, Compose, recuperación y reposo documentados en [Kubernetes local](KUBERNETES_LOCAL.md).
4. Integrar al informe el [diseño empresarial](DISENO_DATA_CENTER.md) y la [comparación a 36 meses](COMPARACION_TECNICA_Y_ECONOMICA.md), ya documentados; separar hipótesis, mediciones y precios. No se autoriza implementar ni comprar esa arquitectura.

## Seguimiento operativo

Solicitudes, respuesta, latencia, CPU/RAM por réplica y comprobación de disponibilidad. Prometheus conserva series y Grafana tiene diez paneles con consulta validada por API. Exportación íntegra y recuperación independiente del historial/panel comprobadas. [Alcance y límites](MONITOREO_LOCAL.md); el paso 8 posterior comprobó carga/escalado/fallo dentro de los límites de esta PC.

## Carga y recuperación comprobadas

[Protocolo y resultados](PRUEBAS_CARGA_Y_RECUPERACION.md): 2700 lecturas a 12/s, sin errores, p95 47/47/63 ms; controlador temporal Prometheus entre dos y tres réplicas, pod repuesto en 16.668 s, datos/secuencias preservados y SQL restaurado. Un alumno/matrícula ficticios añadidos y conservados: 36 de cada uno. Reporte analítico mantiene su corte anterior. No implica HPA permanente ni continuidad ante pérdida del host.

## Escenario empresarial de referencia

El paso 9 prepara un escenario distinto del volumen real de la PC: media inicial 2 solicitudes/s, pico 50/s, crecimiento anual 30 %, tres nodos lógicos 8 vCPU/32 GiB y objetivos de disponibilidad/recuperación sujetos a validación. [Diseño](DISENO_DATA_CENTER.md), [comparación](COMPARACION_TECNICA_Y_ECONOMICA.md) y [fuentes](FUENTES_DISENO.md). Es análisis documental; no cambia las funciones ni los límites de la aplicación ejecutada, no integra INUDI real ni añade servidores al proyecto.

## Cuotas y evidencia visual comprobadas

Capacidad de datos y tasas de red explícitas en [cuotas de disco/red](CUOTAS_DISCO_Y_RED.md). [Grafana y DAG de Spark](../evidencias/capturas/README.md) capturados y revisados. No cambian las funciones de negocio ni el alcance de una sola PC.

## Copia funcional desde Git

La exigencia del 2026-12-08 incorpora el [arranque desde un clon completo](LEVANTAR_DESDE_CLON.md): referencias descargables Docker, código de construcción de API/cuotas, SQL, seis discos y monitoreo con huellas comprobables. La aclaración posterior del usuario excluye únicamente las capas completas de contenedores por su peso; todos los datos y respaldos permanecen versionados. Cada copia funciona en su propia PC compatible, sin combinar equipos ni integrar INUDI real. Se conservan datos simulados y resultados; las identidades de ejecución y métricas nuevas se regeneran. Los requisitos del motor/OS y el acceso inicial a registros se declaran expresamente; no se promete funcionamiento idéntico en cualquier hardware ni un arranque totalmente sin Internet.

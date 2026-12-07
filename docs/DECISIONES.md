# Registro de decisiones

Usar los estados `confirmada`, `propuesta`, `pendiente` o `reemplazada`. Conservar la historia de una decisión cuando cambie; indicar qué nueva entrada la reemplaza.

| ID | Fecha | Decisión | Motivo y origen | Estado |
| --- | --- | --- | --- | --- |
| D001 | 2026-12-04 | Usar un solo repositorio en la raíz para documentación, material, sistema y datos. | Petición inicial de conservar todo; entonces se anotó trabajo entre PC y laptop. | Repositorio confirmado; alcance corregido a una PC por D024 |
| D002 | 2026-12-04 | Versionar todo, incluidos PDF, temporales, archivos locales portables y respaldos; sin patrones de exclusión. | Evitar trabajo que quede únicamente en un equipo. Petición explícita del usuario. | Confirmada |
| D003 | 2026-12-04 | Registrar futuras especificaciones, índice, configuración, decisiones y avances dentro del repositorio. | Petición explícita del usuario de conservar todas las anotaciones. | Confirmada |
| D004 | 2026-12-04 | Conservar Git, `main`, el historial y `origin` existentes. | La raíz ya tenía el commit `d2dad6f` y remoto configurado; los 25 PDF ya estaban versionados. | Confirmada por inspección |
| D005 | 2026-12-04 | Planificar un prototipo de matrículas y análisis de actividad inspirado en INUDI Perú. | Caso propuesto en la conversación para una plataforma educativa; el alcance exacto sigue ajustable. | Propuesta base |
| D006 | 2026-12-04 | Usar datos de prueba y un entorno independiente de producción. | El trabajo es un prototipo académico; no se ha autorizado intervenir la plataforma real. | Base de planificación |
| D007 | 2026-12-04 | Seguir la ruta Docker, Kubernetes, Spark, Prometheus y Grafana. | Alinea los cinco módulos de la guía con el material del curso. Son elecciones de implementación, no todas marcas obligatorias. | Propuesta |
| D008 | 2026-12-04 | Elegir nube después de comprobar recursos, créditos y presupuesto. | No hay cuenta ni oferta verificada. AWS, Azure y Google Cloud se discutieron como alternativas. | Reemplazada por D021 el 2026-12-07 |
| D009 | 2026-12-04 | Exportar y restaurar la base de datos mediante respaldos versionados. | Git no transporta automáticamente datos dentro de un volumen Docker o un servidor de base de datos. | Implementada en etapa 1; detalle en D015 |
| D010 | 2026-12-04 | No limpiar temporales ni excluir archivos por ser derivados. | El usuario quiere conservar también esos archivos. Los temporales de esta etapa quedan dentro del repositorio. | Confirmada |
| D011 | 2026-12-04 | No crear ni conservar un `.gitignore` del proyecto, aunque esté vacío o solo contenga comentarios. | Aclaración del usuario: quiere incluir todo y no quiere ese archivo. Se eliminó y se amplió la regla permanente de D002. | Confirmada |
| D012 | 2026-12-04 | Usar Python/FastAPI y PostgreSQL para la base local; HTML/CSS/JavaScript para la interfaz posterior. | Decisión de implementación al iniciar el sistema solicitado; la guía no impone lenguaje ni framework web. | API/BD e interfaz aplicadas; detalle de interfaz en D025 |
| D013 | 2026-12-04 | Empezar con API y catálogo persistente, después alumnos y matrículas. | Trabajo paso a paso y PC de aproximadamente 8 GiB RAM; los demás módulos se incorporarán por etapas. | Aplicada |
| D014 | 2026-12-04 | Publicar solo la API en 127.0.0.1:8010 y mantener PostgreSQL en red interna. | El puerto 8000 ya estaba ocupado. Se conservó el servicio existente. | Aplicada |
| D015 | 2026-12-04 | Exportar SQL antes de sincronizar; restaurarlo al iniciar en un entorno sin volumen. | Conservar datos recuperables; restauración con SHA-256 y transacción, sin borrar la base completa. | Implementada; restauración en otra base local probada; alcance de una PC según D024 |
| D016 | 2026-12-04 | Desactivar telemetría nativa de FastAPI en esta etapa y conservar logs propios. | Se observó incompatibilidad de FastAPI 0.165.1 con la firma get_logger de OpenTelemetry API 1.46.0. Se conservaron incidencia y solución. | Aplicada |
| D017 | 2026-12-04 | Identificar alumnos por correo validado, recortado y en minúsculas, con unicidad en PostgreSQL. | Evitar altas duplicadas incluso con solicitudes simultáneas. Los nombres no son identificadores únicos. | Implementada y probada |
| D018 | 2026-12-04 | Permitir una matrícula por alumno/curso con restricción UNIQUE y claves foráneas. | Petición del usuario de evitar duplicados. Se comprobó concurrencia de ocho solicitudes y rechazo SQL directo. | Implementada y probada |
| D019 | 2026-12-04 | Actualizar bases con migraciones numeradas, inmutables después de aplicar, registradas con SHA-256. | Conservar cursos/datos sin reinicializar el volumen. Respaldar antes de cambiar y aplicar dentro de transacción. | Implementada y probada; ejecución en una PC según D024 |
| D020 | 2026-12-04 | Mantener por ahora matrícula ACTIVA sin cohortes, reingresos o anulación; fechas de API/filtros en UTC. | Alcance acotado de esta etapa. La interfaz y futuros cambios del proceso se abordarán después. | Aplicada |
| D021 | 2026-12-07 | Ejecutar todo el sistema y sus componentes en local, sin desplegar en nube ni contratar hosting. | Instrucción explícita del usuario. Se mantiene GitHub para sincronizar archivos, según el acuerdo previo. Reemplaza D008. | Confirmada |
| D022 | 2026-12-07 | Conservar la comparación física/cloud como análisis teórico y registrar la diferencia entre despliegue local y guía híbrida/cloud. | Mantener trazabilidad académica sin desplegar servicios externos ni afirmar aceptación docente no comprobada. | Planificada; aceptación académica no verificada |
| D023 | 2026-12-07 | Dimensionar la pila local antes de integrar todos los servicios; evaluar uno o dos equipos en LAN según mediciones. | Se había supuesto una laptop adicional; el usuario corrigió esa suposición. | Reemplazada por D024; no se evaluarán otros equipos |
| D024 | 2026-12-07 | Desarrollar y ejecutar todos los componentes únicamente en esta PC; conservar GitHub para versionar todos los archivos. | Aclaración explícita del usuario: solo dispone de esta PC. Elimina tareas de laptop y reparto entre máquinas. Medir recursos y ajustar cuotas/perfiles aquí; viabilidad integrada todavía pendiente. | Confirmada; reemplaza D023 y las referencias anteriores a trabajo entre equipos |
| D025 | 2026-12-07 | Servir HTML/CSS/JavaScript locales desde la misma API; `/` para pantallas, `/assets/` para recursos y `/api/v1` para el resumen JSON anterior. | Implementar pantallas solicitadas sin añadir servidor, puerto, compilación, CDN ni dependencias; API/imagen 0.3.0. | Implementada y probada en esta PC |
| D026 | 2026-12-07 | Usar páginas de 20 y selector paginado de alumnos; mostrar fechas Lima y conservar filtros diarios UTC etiquetados. | Evitar listas truncadas, conservar el contrato de la API y mostrar mensajes de duplicados/disponibilidad sin reintentar escrituras automáticamente. | Implementada y probada; 24 comprobaciones de navegador |
| D027 | 2026-12-07 | Operar el prototipo y el ensayo de recuperación por turnos; medir antes de integrar servicios futuros. | 7.83 GiB físicos, Docker 3.74 GiB y aproximadamente 536–551 MiB libres en Windows durante cinco muestras. No cambiar WSL global ni asumir que toda la pila cabe. | Modos normal/ensayo/reposo aplicados; capacidad futura pendiente |
| D028 | 2026-12-07 | Recuperar en proyecto, redes, contenedores y volumen nuevos; pausar el principal, exportar la copia y reanudar el principal intacto. | Verificación autorizada del paso 4 sin sobrescribir datos de trabajo; conservar configuración, snapshots, SQL y logs de la copia. | Probada; recuperación manual medida en 23.405 s, sin equivalencia a HA o R09 |
| D029 | 2026-12-07 | Kubernetes con k3d 5.9.0/K3s 1.37.3+k3s1, un nodo de 2 CPU/2.5 GiB y proxy 0.25 CPU/64 MiB; desactivar componentes opcionales del piloto. | Recursos de esta PC, sin arrancar/modificar Minikube existente. Binario k3d verificado incluido y kubectl interno sin tocar contexto global. | Implementada, medida y probada |
| D030 | 2026-12-07 | Mantener PostgreSQL principal en Compose; dos pods de API acceden mediante Service/EndpointSlice y políticas, API Compose detenida al usar 8010 en Kubernetes. | Conservar una sola fuente de datos; evitar duplicar servicios y cambios de volumen. Logs por pod y SQL quedan en Git. | Probada con registros, concurrencia, respaldo y restauración |
| D031 | 2026-12-07 | API/imagen 0.4.0 con encabezado/registro de instancia; sondas, cierre gradual y pruebas de sustitución sin estado. | Identificar balanceo y preservar operación/datos; no equiparar dos pods en un host con disponibilidad física ni completar automáticamente el paso 8. | Balanceo 18/12 y sustitución observada en 8.622 s; 34 casos API aprobados |
| D032 | 2026-12-07 | Usar INUDI Perú y vocabulario del proceso en sistema, informe, diapositivas y nuevas capturas. Notas internas, laboratorio/prototipo, asignatura, versiones editoriales y referencias a IA/asistentes quedan en documentación de trabajo. | Solicitud explícita del usuario. Conservar fuentes, respaldos/histórico y describir verazmente entorno, datos y límites. | Aplicada a interfaz, catálogo, índice e instrucciones; entregables finales pendientes |
| D033 | 2026-12-07 | Separar corte operativo y escenario generado de 100 000 matrículas/200 000 solicitudes, semilla 20261207. Publicar únicamente resultados operativos validados. | Evitar atribuir datos de carga a operaciones/clientes; referencia Python independiente. | Dos fuentes procesadas y contrastadas; reporte consultable |
| D034 | 2026-12-07 | Spark Standalone en Compose con Master/dos Workers/driver, ocho particiones, caché en memoria y Kubernetes/API pausados durante cálculo. | Recursos limitados de esta PC; 22 muestras y máximo conjunto observado de 1437.87 MiB entre contenedores. Primer intento agotó 180 hilos; ajuste a 320 PIDs, Java con dos procesadores y sin AQE. | Probada; aplicación reanudada, sin afirmar simultaneidad de toda la pila |
| D035 | 2026-12-07 | Persistir resúmenes JSONB en PostgreSQL mediante migración 004; consultar último corte desde la misma API/pantalla sin lanzar Spark. | Mantener una única fuente de negocio y evitar otro servicio/puerto. Deshabilitar Swagger/OpenAPI públicos; referencias técnicas permanecen internas. | API/UI probadas; cinco tablas/cuatro secuencias restauradas iguales |
| D036 | 2026-12-07 | Prometheus/Grafana/Blackbox en Compose con cuotas; scrape 15 s y retención 24 h/128 MB de bloques. | Medición de esta PC: seguimiento 212.59–214.26 MiB y pila normal unos 902 MiB; Spark pausa también monitoreo. | Implementado y probado por API; revisión visual pendiente |
| D037 | 2026-12-07 | Métricas por réplica en 9000 interno, descubrimiento Kubernetes con TLS/RBAC de lectura y token regenerable por stdin a tmpfs. | Evitar cardinalidad por alumno/URL y no confundir el balanceador con una sola instancia; sin socket Docker en servicios. | Seis objetivos, histogramas, CPU/RAM y consulta Grafana verificados |
| D038 | 2026-12-07 | Exportar todos los archivos TSDB/WAL y SQLite con servicios detenidos; archivo gzip con SHA individual y restauración en volúmenes nuevos. | No dejar historial solo en volúmenes ni copiar bases activas; integrar cierre y sincronización sin gitignore. | Historial y panel iguales; copia final exportada y detenida; reinicio integrado correcto |

## Plantilla de nueva entrada

```text
ID:
Fecha y zona:
Tema:
Decisión o propuesta:
Motivo:
Origen (usuario, guía, evidencia o criterio de implementación):
Estado:
Archivos y componentes afectados:
Verificación o condición pendiente:
Reemplaza a:
```

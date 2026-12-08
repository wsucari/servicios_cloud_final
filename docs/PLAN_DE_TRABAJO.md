# Plan completo: sistema INUDI en local

Actualizado: 2026-12-07, America/Lima. Plan anterior conservado en [Histórico 2026-12-04](historico/PLAN_DE_TRABAJO_2026-12-04.md).

## Decisión vigente

Todo el sistema y sus servicios se ejecutarán en esta única PC. No se planifica un segundo equipo. No se contratarán ni desplegarán servicios en AWS, Azure, Google Cloud u otro hosting. Se mantiene GitHub para versionar y conservar todos los archivos. La aclaración del usuario queda registrada en D024 y reemplaza la alternativa de varios equipos de D023.

Esto adapta el despliegue solicitado en la guía, que pide un prototipo híbrido/cloud. La diferencia está registrada en [Requisitos y rúbrica](REQUISITOS_Y_RUBRICA.md); no se presupone aceptación del docente. La comparación física frente a nube se conserva como análisis documental, sin desplegar servicios externos.

## En qué paso vamos

**Pasos 0 a 8 probados, paso 9 documental y paso 10 con informe y presentación incorporados.** Se completaron las [cuotas de disco/red](CUOTAS_DISCO_Y_RED.md) y las [capturas reales de Grafana y Spark UI/DAG](../evidencias/capturas/README.md). Se conservan las pruebas históricas de carga, escalado y recuperación, diferenciadas de las nuevas verificaciones. Spark y el sistema normal funcionan por turnos por los recursos de esta PC. El diseño empresarial sigue siendo documental y la brecha respecto del despliegue cloud original permanece declarada.

| Paso | Trabajo | Estado | Resultado de salida |
| --- | --- | --- | --- |
| 0 | Documentación, Git y alcance | Hecho | Material, decisiones, bitácora y política de conservar todo. |
| 1 | Base local y catálogo | Hecho | FastAPI/PostgreSQL en Docker, cursos y salud de servicios. |
| 2 | Alumnos y matrículas | Hecho | Registro/consultas, filtros y duplicados protegidos por PostgreSQL. |
| 3 | Interfaz web | Hecho | Cursos, alumnos y matrículas desde pantallas; flujo y duplicados comprobados. |
| 4 | Recursos, red y recuperación local | Hecho | Capacidad medida, aislamiento probado y restauración con volumen nuevo, sin alterar el principal. |
| 5 | Kubernetes local | Hecho | K3s/k3d, dos réplicas, balanceo 18/12, aislamiento, datos conservados y pod repuesto automáticamente. |
| 6 | Dataset, Spark y reportes | Cálculo y DAG en Spark UI comprobados | Dos ejecutores con 240/159 tareas, 32 particiones en caché, referencias iguales, reporte, respaldo y restauración. |
| 7 | Prometheus y Grafana locales | Implementado y revisado visualmente | Seis objetivos, diez paneles, capturas y recuperación del historial. |
| 8 | Escalabilidad y recuperación | Probado con alcance local acotado | 12 solicitudes/s, 2700 lecturas, controlador Prometheus 2→3→2, fallo de pod y recuperación; SQL y capturas conservados. |
| 9 | Diseño del data center y comparación | Documentado y cálculos verificados | Carga, capacidad N+1, rack/red, energía/UPS/frío, TCO 36 meses y fuentes; sin compra ni despliegue. |
| 10 | Informe, presentación y sustentación | Pendiente | Entregables y demostración integrados. |

La ejecución local está probada dentro de sus límites; faltan el informe y las diapositivas. La adaptación exclusivamente local no acredita aceptación académica ni cumplimiento del despliegue cloud. No se asigna un porcentaje global.

## Paso 0. Preparación y documentación - hecho

- [x] Revisar la guía y el material del curso.
- [x] Preparar README, especificaciones, arquitectura, índice, bitácora y decisiones.
- [x] Conservar Git, remoto e historial; incluir todos los archivos sin `.gitignore`.
- [x] Registrar el cambio a ejecución completamente local.

## Paso 1. API y PostgreSQL - hecho

- [x] API FastAPI y PostgreSQL en contenedores con configuración portable.
- [x] Catálogo de tres cursos ficticios y rutas de salud/disponibilidad.
- [x] CPU/RAM locales declaradas, redes de entrada/datos y logs conservados.
- [x] Exportación SQL, SHA-256 y restauración a otra base local.

## Paso 2. Alumnos y matrículas - hecho

- [x] Registrar y consultar alumnos con correo validado, normalizado y único.
- [x] Registrar y consultar matrículas por alumno y curso, sin duplicados.
- [x] Validar referencias, actividad, filtros y paginación.
- [x] Proteger integridad con transacciones, claves foráneas y UNIQUE.
- [x] Actualizar el esquema con migración versionada sin reinicializar cursos.
- [x] Probar solicitudes simultáneas, rechazo SQL directo, respaldo/restauración y secuencias.

## Paso 3. Interfaz web - hecho

Tecnología implementada: HTML, CSS y JavaScript servidos por FastAPI en el mismo puerto local. Uso y capturas en [Pantallas locales](INTERFAZ_LOCAL.md).

- [x] Diseñar navegación y pantallas de cursos, alumnos y matrículas.
- [x] Mostrar el catálogo desde datos reales de la API.
- [x] Crear formulario/listado de alumnos con búsqueda y validaciones visibles.
- [x] Crear matrícula seleccionando alumno y curso; presentar el resultado y explicar un conflicto 409.
- [x] Listar y filtrar matrículas desde la API.
- [x] Manejar carga, listas vacías, errores de validación y servicio no disponible.
- [x] Presentar fechas en America/Lima, conservando el contrato UTC de la API.
- [x] Verificar el flujo completo en navegador y conservar capturas reales.

Criterio de salida: completar una matrícula desde las pantallas y comprobar que repetirla no crea otro registro. La documentación `/docs` no sustituye estas pantallas. Los reportes analíticos se añadirán en el paso 6, cuando existan resultados de Spark.

## Paso 4. Capacidad, red y recuperación local - hecho

- [x] PC revisada: aproximadamente 7.8 GiB RAM y 12 procesadores lógicos.
- [x] Scripts de inicio, migración, respaldo, restauración y sincronización.
- [x] Restauración verificada en otra base del servidor local.
- [x] Actualizar CPU/RAM/discos: 7.83 GiB RAM, 6 núcleos/12 hilos; Docker 3.74 GiB y cinco muestras conservadas.
- [x] Medir consumo y definir recuperación/pruebas secuenciales, pausando el principal; la holgura futura es un criterio de planificación, no RAM ya reservada.
- [x] Recrear contenedores/redes/volumen independientes; restaurar SQL y comparar todas las filas/secuencias sin sobrescribir el volumen de trabajo.
- [x] Verificar loopback 8010, DNS/TCP API/PostgreSQL, base sin puerto host y denegación desde la red de entrada.
- [x] Documentar CPU/RAM/PIDs y completar límites efectivos de capacidad de disco y velocidad de red; ver [cuotas verificadas](CUOTAS_DISCO_Y_RED.md).
- [x] Definir modos normal, recuperación y reposo, con comandos que exportan datos y conservan volúmenes/artefactos.

Detalle en [Recursos y recuperación local](RECURSOS_Y_RECUPERACION_LOCAL.md). Se recuperaron 3 cursos, 28 alumnos, 28 matrículas, migración y secuencias; API saludable en la copia a los 23.405 segundos medidos. Se probaron nuevas altas/duplicados solo en la copia, se exportó y se dejó detenida; el principal volvió saludable con el mismo volumen y contenido.

No está comprobado que Kubernetes, Spark y monitoreo quepan simultáneamente. Windows tenía aproximadamente 536–551 MiB libres durante las muestras. Los siguientes componentes se probarán por etapas con mediciones nuevas, sin asumir recursos disponibles ni añadir otro equipo. Git conserva respaldos; no replica una base activa en tiempo real.

## Paso 5. Orquestación local - hecho

- [x] K3s 1.37.3+k3s1 mediante k3d 5.9.0: un nodo, 2 CPU/2.5 GiB, proxy de 64 MiB y componentes opcionales desactivados.
- [x] Manifiestos, configuración, k3d verificado/versionado y scripts de inicio/parada/exportación dentro del repositorio, sin alterar el contexto global.
- [x] Service/EndpointSlice hacia el mismo PostgreSQL principal de Compose; logs por pod en el repositorio y respaldo lógico del principal.
- [x] Dos réplicas y Service NodePort detrás de la entrada loopback 8010; 30 consultas repartidas 18/12.
- [x] Startup/readiness/liveness, cierre gradual, requests/limits, ResourceQuota y NetworkPolicy con denegación por defecto; sonda aislada bloqueada.
- [x] Sustitución automática observada en 8.622 s, diez lecturas HTTP 200 durante la prueba, matrícula/filas/secuencias conservadas, SQL restaurado y 34 casos de API aprobados.
- [x] Comandos, eventos, estados y tres muestras: aproximadamente 685–687 MiB entre nodo (incluye pods), proxy y PostgreSQL. Cierre/reinicio integrado probado.

Criterio de salida: réplicas atendiendo detrás de una entrada estable en local. Varios nodos contenedorizados en una sola PC comparten el mismo punto de fallo físico; no demuestran continuidad ante la pérdida de esa PC.

Uso y límites en [Kubernetes local](KUBERNETES_LOCAL.md). No se instaló HPA. Prometheus/Grafana y carga/escalado/fallo están probados después en los pasos 7/8; consultar sus alcances y límites.

## Paso 6. Datos, Spark y reportes - hecho

- [x] Definir esquema, semilla y volumen de un dataset ficticio de matrículas y actividad.
- [x] Exportar o generar entradas reproducibles, sin datos de producción.
- [x] Desplegar Spark Master + 2 Workers locales con acceso al mismo dataset y cuotas medidas.
- [x] Implementar PySpark: matrículas por curso, actividad por horario y resumen de errores según los datos disponibles.
- [x] Ejecutar con `spark-submit` y comprobar resultados frente a un conjunto de referencia.
- [x] Conservar DAG, etapas, tareas distribuidas y uso de memoria; no limitar evidencia a procesos encendidos.
- [x] Guardar entradas, scripts, salidas y registros dentro del repositorio.
- [x] Exponer resultados mediante API y añadir una pantalla de reportes.

Criterio de salida verificado: trabajo distribuido y resultados contrastados consultables desde el sistema. Corte operativo separado del escenario generado de 100 000 matrículas/200 000 solicitudes. [Resultados, recursos, incidente inicial y evidencias](ANALITICA_Y_REPORTES.md). La guía no fija una cantidad obligatoria de registros; el tamaño se justificará con el caso y los recursos.

## Paso 7. Monitoreo local - implementado y probado por API

- [x] Añadir Prometheus y exportadores con configuración y retención documentadas.
- [x] Instrumentar la API y los recursos del entorno.
- [x] Crear paneles Grafana de CPU, RAM, latencia y disponibilidad; añadir tráfico/errores para interpretar las pruebas.
- [x] Verificar que las métricas corresponden a los servicios ejecutados.
- [x] Conservar configuración de paneles, datos/evidencias y comandos de recuperación.

TSDB con muestras, seis objetivos y diez paneles aprovisionados. Consulta real, recuperación e [inspección visual con capturas](../evidencias/capturas/README.md) comprobadas. [Evidencias y límites](MONITOREO_LOCAL.md).

## Paso 8. Carga, escalabilidad y fallo controlado - probado

- [x] Definir carga, duración, métricas, umbrales y criterios de éxito antes de ensayar.
- [x] Implementar la política de escalado elegida según la capacidad disponible y observar su actuación.
- [x] Registrar comportamiento sin carga y con carga: réplicas, latencia, errores y recursos.
- [x] Detener una réplica de aplicación o un Worker y observar recuperación automática.
- [x] Medir el tiempo de recuperación y verificar integridad de matrículas/resultados.
- [x] Guardar evidencia antes/durante/después y documentar fallos, correcciones y límites.

La primera prueba propuesta es sobre una réplica de aplicación; la caída de un Worker también puede ensayarse dentro de esta PC. Todos comparten el mismo equipo físico: no se demostrará continuidad ante el apagado de la PC ni se atribuirá ese resultado a las pruebas de procesos o contenedores.

## Paso 9. Data center y comparación documental - preparado

- [x] Definir carga empresarial, crecimiento y disponibilidad objetivo del caso INUDI.
- [x] Dimensionar cómputo, RAM, almacenamiento, red y redundancia.
- [x] Calcular energía, UPS/respaldo y climatización, con supuestos y unidades.
- [x] Preparar diagramas de la solución física y distinguirla del tamaño del laboratorio.
- [x] Comparar técnicamente y económicamente infraestructura física con una alternativa cloud teórica, usando cargas y periodos equivalentes.
- [x] Registrar fuentes y fechas de precios cuando se elabore el cálculo; distinguir gasto real del laboratorio de estimaciones.

[Diseño](DISENO_DATA_CENTER.md), [comparación](COMPARACION_TECNICA_Y_ECONOMICA.md), [fuentes](FUENTES_DISENO.md) y [verificación](../evidencias/diseno/revision-final.json). TCO estimado 36 meses: físico USD 76 767.31; Azure USD 55 708.91. Quedan cotizaciones, autonomía UPS y pruebas empresariales para una eventual implementación; no son tareas de despliegue autorizadas. Este paso produce documentos y cálculos: no compra hardware, no crea cuentas cloud ni despliega servidores externos.

## Antes del cierre del paso 10

- [x] Implementar y verificar cuotas de disco/red de R03 en el alcance local disponible.
- [x] Completar inspección/capturas reales de Grafana.
- [x] Auditar y capturar el DAG real en Spark History de una ejecución conservada (R06).
- [ ] Conservar explícita la adaptación sin nube y su aceptación académica no confirmada.

Las cuotas y evidencias visuales ya pueden alimentar el informe; conservar los límites de cada medición. [Revisión previa](REVISION_PREVIA_AL_INFORME.md).

## Paso 10. Informe y sustentación

Redacción entregada por chat y [PDF de 48 páginas aportado por el usuario](<../entregables/informe/Informe - Proyecto Final.pdf>). [Presentación Canva preparada](PRESENTACION_CANVA.md) y [PDF de diez diapositivas](<../entregables/presentacion/Diapositivas - Proyecto Final.pdf>). [Revisión y observaciones de los documentos](REVISION_ENTREGABLES.md); no se alteran los originales recibidos.

- [x] Completar el [índice del informe](INDICE_INFORME.md) con decisiones y evidencias de cada paso.
- [x] Explicar la ejecución exclusivamente local y su diferencia con el despliegue híbrido/cloud pedido por la guía.
- [x] Auditar la [matriz de requisitos](REQUISITOS_Y_RUBRICA.md), separando lo probado, lo adaptado y lo pendiente.
- [ ] Aplicar [Normas de presentación](NORMAS_PRESENTACION.md): sin etiquetas internas, nombre de nuestra asignatura, versiones editoriales ni referencias a IA/asistentes en sistema, informe, diapositivas y capturas.
- [x] Incorporar y revisar el informe PDF entregado por el usuario; conservar observaciones de portada/maquetación.
- [x] Preparar máximo 10 diapositivas de alto contraste, con imágenes y sin textos internos.
- [x] Revisar integridad del repositorio y respaldos junto con los documentos finales; clon y restauraciones comprobados en esta PC.

## Forma de trabajo en todos los pasos

- Actualizar bitácora, decisiones, configuración y matriz junto con cada avance.
- Conservar código, SQL, datasets, salidas, logs, capturas y temporales; sin `.gitignore`.
- Respaldar datos modificados y comprobar que los archivos estén incluidos en Git y en el remoto al sincronizar.
- No marcar tareas terminadas por tener archivos de configuración sin haberlas ejecutado y probado.
- Documentar límites del laboratorio sobre esta única PC sin atribuirle disponibilidad de producción.

Las conclusiones del informe deben basarse en pruebas reales y distinguir los resultados históricos de las verificaciones posteriores.

## Diferencia de alcance por declarar

- [ ] Registrar expresamente cualquier indicación académica sobre la adaptación local que se reciba, sin suponerla de antemano.

## Fuera del alcance mínimo actual

Despliegue o contratación cloud, integración con INUDI real, pagos, alojamiento de videos, certificados, cohortes/reingresos y un LMS completo. Autenticación y otras ampliaciones solo se incorporarán si se solicita ampliar el alcance del prototipo.

La entrega incluye la [guía para levantar desde un clon](LEVANTAR_DESDE_CLON.md), los datos y respaldos completos. Por aclaración posterior del usuario, las imágenes públicas se descargan y API/cuotas se construyen desde el código; sus capas completas no se suben a Git. Esta excepción no alcanza las seis imágenes de discos de datos.

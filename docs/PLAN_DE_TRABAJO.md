# Plan completo: sistema INUDI en local

Actualizado: 2026-12-07, America/Lima. Plan anterior conservado en [HistÃ³rico 2026-12-04](historico/PLAN_DE_TRABAJO_2026-12-04.md).

## DecisiÃ³n vigente

Todo el sistema y sus servicios se ejecutarÃ¡n en esta Ãºnica PC. No se planifica un segundo equipo. No se contratarÃ¡n ni desplegarÃ¡n servicios en AWS, Azure, Google Cloud u otro hosting. Se mantiene GitHub para versionar y conservar todos los archivos. La aclaraciÃ³n del usuario queda registrada en D024 y reemplaza la alternativa de varios equipos de D023.

Esto adapta el despliegue solicitado en la guÃ­a, que pide un prototipo hÃ­brido/cloud. La diferencia estÃ¡ registrada en [Requisitos y rÃºbrica](REQUISITOS_Y_RUBRICA.md); no se presupone aceptaciÃ³n del docente. La comparaciÃ³n fÃ­sica frente a nube se conserva como anÃ¡lisis documental, sin desplegar servicios externos.

## En quÃ© paso vamos

**Pasos 0 a 6 terminados; siguiente: paso 7, Prometheus y Grafana.** El paso 6 comprobÃ³ [dos Workers con tareas, referencias independientes, cachÃ©, DAG, reporte y restauraciÃ³n](ANALITICA_Y_REPORTES.md). Spark opera con aplicaciÃ³n pausada por los recursos de esta PC. El paso 5 comprobÃ³ [dos rÃ©plicas, balanceo, aislamiento y sustituciÃ³n de pod](../evidencias/kubernetes/verificacion-actual.json), restauraciÃ³n y 34 casos de API a travÃ©s de Kubernetes. Se conserva la evidencia anterior. La sustituciÃ³n bÃ¡sica no completa escalado/carga/dashboards del paso 8 ni demuestra viabilidad de toda la pila simultÃ¡nea.

| Paso | Trabajo | Estado | Resultado de salida |
| --- | --- | --- | --- |
| 0 | DocumentaciÃ³n, Git y alcance | Hecho | Material, decisiones, bitÃ¡cora y polÃ­tica de conservar todo. |
| 1 | Base local y catÃ¡logo | Hecho | FastAPI/PostgreSQL en Docker, cursos y salud de servicios. |
| 2 | Alumnos y matrÃ­culas | Hecho | Registro/consultas, filtros y duplicados protegidos por PostgreSQL. |
| 3 | Interfaz web | Hecho | Cursos, alumnos y matrÃ­culas desde pantallas; flujo y duplicados comprobados. |
| 4 | Recursos, red y recuperaciÃ³n local | Hecho | Capacidad medida, aislamiento probado y restauraciÃ³n con volumen nuevo, sin alterar el principal. |
| 5 | Kubernetes local | Hecho | K3s/k3d, dos rÃ©plicas, balanceo 18/12, aislamiento, datos conservados y pod repuesto automÃ¡ticamente. |
| 6 | Dataset, Spark y reportes | Hecho | Dos ejecutores con 240/159 tareas, 32 particiones en cachÃ©, referencias iguales, reporte, respaldo y restauraciÃ³n. |
| 7 | Prometheus y Grafana locales | Pendiente | CPU, RAM, latencia y disponibilidad visibles. |
| 8 | Escalabilidad y recuperaciÃ³n | Pendiente | Prueba de carga y recuperaciÃ³n automÃ¡tica documentadas. |
| 9 | DiseÃ±o del data center y comparaciÃ³n | Pendiente | CÃ¡lculos fÃ­sicos y comparaciÃ³n teÃ³rica con nube. |
| 10 | Informe, presentaciÃ³n y sustentaciÃ³n | Pendiente | Entregables y demostraciÃ³n integrados. |

Los pasos 0 a 6 completados no significan que toda la rÃºbrica estÃ© cubierta: faltan monitoreo, escalado, pruebas integradas y entregables. No se asigna un porcentaje de avance sin un criterio acordado.

## Paso 0. PreparaciÃ³n y documentaciÃ³n - hecho

- [x] Revisar la guÃ­a y el material del curso.
- [x] Preparar README, especificaciones, arquitectura, Ã­ndice, bitÃ¡cora y decisiones.
- [x] Conservar Git, remoto e historial; incluir todos los archivos sin `.gitignore`.
- [x] Registrar el cambio a ejecuciÃ³n completamente local.

## Paso 1. API y PostgreSQL - hecho

- [x] API FastAPI y PostgreSQL en contenedores con configuraciÃ³n portable.
- [x] CatÃ¡logo de tres cursos ficticios y rutas de salud/disponibilidad.
- [x] CPU/RAM locales declaradas, redes de entrada/datos y logs conservados.
- [x] ExportaciÃ³n SQL, SHA-256 y restauraciÃ³n a otra base local.

## Paso 2. Alumnos y matrÃ­culas - hecho

- [x] Registrar y consultar alumnos con correo validado, normalizado y Ãºnico.
- [x] Registrar y consultar matrÃ­culas por alumno y curso, sin duplicados.
- [x] Validar referencias, actividad, filtros y paginaciÃ³n.
- [x] Proteger integridad con transacciones, claves forÃ¡neas y UNIQUE.
- [x] Actualizar el esquema con migraciÃ³n versionada sin reinicializar cursos.
- [x] Probar solicitudes simultÃ¡neas, rechazo SQL directo, respaldo/restauraciÃ³n y secuencias.

## Paso 3. Interfaz web - hecho

TecnologÃ­a implementada: HTML, CSS y JavaScript servidos por FastAPI en el mismo puerto local. Uso y capturas en [Pantallas locales](INTERFAZ_LOCAL.md).

- [x] DiseÃ±ar navegaciÃ³n y pantallas de cursos, alumnos y matrÃ­culas.
- [x] Mostrar el catÃ¡logo desde datos reales de la API.
- [x] Crear formulario/listado de alumnos con bÃºsqueda y validaciones visibles.
- [x] Crear matrÃ­cula seleccionando alumno y curso; presentar el resultado y explicar un conflicto 409.
- [x] Listar y filtrar matrÃ­culas desde la API.
- [x] Manejar carga, listas vacÃ­as, errores de validaciÃ³n y servicio no disponible.
- [x] Presentar fechas en America/Lima, conservando el contrato UTC de la API.
- [x] Verificar el flujo completo en navegador y conservar capturas reales.

Criterio de salida: completar una matrÃ­cula desde las pantallas y comprobar que repetirla no crea otro registro. La documentaciÃ³n `/docs` no sustituye estas pantallas. Los reportes analÃ­ticos se aÃ±adirÃ¡n en el paso 6, cuando existan resultados de Spark.

## Paso 4. Capacidad, red y recuperaciÃ³n local - hecho

- [x] PC revisada: aproximadamente 7.8 GiB RAM y 12 procesadores lÃ³gicos.
- [x] Scripts de inicio, migraciÃ³n, respaldo, restauraciÃ³n y sincronizaciÃ³n.
- [x] RestauraciÃ³n verificada en otra base del servidor local.
- [x] Actualizar CPU/RAM/discos: 7.83 GiB RAM, 6 nÃºcleos/12 hilos; Docker 3.74 GiB y cinco muestras conservadas.
- [x] Medir consumo y definir recuperaciÃ³n/pruebas secuenciales, pausando el principal; la holgura futura es un criterio de planificaciÃ³n, no RAM ya reservada.
- [x] Recrear contenedores/redes/volumen independientes; restaurar SQL y comparar todas las filas/secuencias sin sobrescribir el volumen de trabajo.
- [x] Verificar loopback 8010, DNS/TCP API/PostgreSQL, base sin puerto host y denegaciÃ³n desde la red de entrada.
- [x] Documentar cuotas CPU/RAM/PIDs y ausencia actual de cuotas de disco/IOPS/ancho de banda; no se afirma incompatibilidad del runtime sin probarla. R03 sigue parcial.
- [x] Definir modos normal, recuperaciÃ³n y reposo, con comandos que exportan datos y conservan volÃºmenes/artefactos.

Detalle en [Recursos y recuperaciÃ³n local](RECURSOS_Y_RECUPERACION_LOCAL.md). Se recuperaron 3 cursos, 28 alumnos, 28 matrÃ­culas, migraciÃ³n y secuencias; API saludable en la copia a los 23.405 segundos medidos. Se probaron nuevas altas/duplicados solo en la copia, se exportÃ³ y se dejÃ³ detenida; el principal volviÃ³ saludable con el mismo volumen y contenido.

No estÃ¡ comprobado que Kubernetes, Spark y monitoreo quepan simultÃ¡neamente. Windows tenÃ­a aproximadamente 536â€“551 MiB libres durante las muestras. Los siguientes componentes se probarÃ¡n por etapas con mediciones nuevas, sin asumir recursos disponibles ni aÃ±adir otro equipo. Git conserva respaldos; no replica una base activa en tiempo real.

## Paso 5. OrquestaciÃ³n local - hecho

- [x] K3s 1.37.3+k3s1 mediante k3d 5.9.0: un nodo, 2 CPU/2.5 GiB, proxy de 64 MiB y componentes opcionales desactivados.
- [x] Manifiestos, configuraciÃ³n, k3d verificado/versionado y scripts de inicio/parada/exportaciÃ³n dentro del repositorio, sin alterar el contexto global.
- [x] Service/EndpointSlice hacia el mismo PostgreSQL principal de Compose; logs por pod en el repositorio y respaldo lÃ³gico del principal.
- [x] Dos rÃ©plicas y Service NodePort detrÃ¡s de la entrada loopback 8010; 30 consultas repartidas 18/12.
- [x] Startup/readiness/liveness, cierre gradual, requests/limits, ResourceQuota y NetworkPolicy con denegaciÃ³n por defecto; sonda aislada bloqueada.
- [x] SustituciÃ³n automÃ¡tica observada en 8.622 s, diez lecturas HTTP 200 durante la prueba, matrÃ­cula/filas/secuencias conservadas, SQL restaurado y 34 casos de API aprobados.
- [x] Comandos, eventos, estados y tres muestras: aproximadamente 685â€“687 MiB entre nodo (incluye pods), proxy y PostgreSQL. Cierre/reinicio integrado probado.

Criterio de salida: rÃ©plicas atendiendo detrÃ¡s de una entrada estable en local. Varios nodos contenedorizados en una sola PC comparten el mismo punto de fallo fÃ­sico; no demuestran continuidad ante la pÃ©rdida de esa PC.

Uso y lÃ­mites en [Kubernetes local](KUBERNETES_LOCAL.md). No hay todavÃ­a HPA, Prometheus/Grafana o carga dimensionada; R09 queda parcial y el paso 8 sigue pendiente como conjunto.

## Paso 6. Datos, Spark y reportes - hecho

- [x] Definir esquema, semilla y volumen de un dataset ficticio de matrÃ­culas y actividad.
- [x] Exportar o generar entradas reproducibles, sin datos de producciÃ³n.
- [x] Desplegar Spark Master + 2 Workers locales con acceso al mismo dataset y cuotas medidas.
- [x] Implementar PySpark: matrÃ­culas por curso, actividad por horario y resumen de errores segÃºn los datos disponibles.
- [x] Ejecutar con `spark-submit` y comprobar resultados frente a un conjunto de referencia.
- [x] Conservar DAG, etapas, tareas distribuidas y uso de memoria; no limitar evidencia a procesos encendidos.
- [x] Guardar entradas, scripts, salidas y registros dentro del repositorio.
- [x] Exponer resultados mediante API y aÃ±adir una pantalla de reportes.

Criterio de salida verificado: trabajo distribuido y resultados contrastados consultables desde el sistema. Corte operativo separado del escenario generado de 100 000 matrÃ­culas/200 000 solicitudes. [Resultados, recursos, incidente inicial y evidencias](ANALITICA_Y_REPORTES.md). La guÃ­a no fija una cantidad obligatoria de registros; el tamaÃ±o se justificarÃ¡ con el caso y los recursos.

## Paso 7. Monitoreo local

- [ ] AÃ±adir Prometheus y exportadores con configuraciÃ³n y retenciÃ³n documentadas.
- [ ] Instrumentar la API y los recursos del entorno.
- [ ] Crear paneles Grafana de CPU, RAM, latencia y disponibilidad; aÃ±adir trÃ¡fico/errores para interpretar las pruebas.
- [ ] Verificar que las mÃ©tricas corresponden a los servicios ejecutados.
- [ ] Conservar configuraciÃ³n de paneles, datos/evidencias y comandos de recuperaciÃ³n.

Criterio de salida: mÃ©tricas almacenadas en TSDB y dashboards con actividad real del prototipo.

## Paso 8. Carga, escalabilidad y fallo controlado

- [ ] Definir carga, duraciÃ³n, mÃ©tricas, umbrales y criterios de Ã©xito antes de ensayar.
- [ ] Implementar la polÃ­tica de escalado elegida segÃºn la capacidad disponible y observar su actuaciÃ³n.
- [ ] Registrar comportamiento sin carga y con carga: rÃ©plicas, latencia, errores y recursos.
- [ ] Detener una rÃ©plica de aplicaciÃ³n o un Worker y observar recuperaciÃ³n automÃ¡tica.
- [ ] Medir el tiempo de recuperaciÃ³n y verificar integridad de matrÃ­culas/resultados.
- [ ] Guardar evidencia antes/durante/despuÃ©s y documentar fallos, correcciones y lÃ­mites.

La primera prueba propuesta es sobre una rÃ©plica de aplicaciÃ³n; la caÃ­da de un Worker tambiÃ©n puede ensayarse dentro de esta PC. Todos comparten el mismo equipo fÃ­sico: no se demostrarÃ¡ continuidad ante el apagado de la PC ni se atribuirÃ¡ ese resultado a las pruebas de procesos o contenedores.

## Paso 9. Data center y comparaciÃ³n documental

- [ ] Definir carga empresarial, crecimiento y disponibilidad objetivo del caso INUDI.
- [ ] Dimensionar cÃ³mputo, RAM, almacenamiento, red y redundancia.
- [ ] Calcular energÃ­a, UPS/respaldo y climatizaciÃ³n, con supuestos y unidades.
- [ ] Preparar diagramas de la soluciÃ³n fÃ­sica y distinguirla del tamaÃ±o del laboratorio.
- [ ] Comparar tÃ©cnicamente y econÃ³micamente infraestructura fÃ­sica con una alternativa cloud teÃ³rica, usando cargas y periodos equivalentes.
- [ ] Registrar fuentes y fechas de precios cuando se elabore el cÃ¡lculo; distinguir gasto real del laboratorio de estimaciones.

Este paso produce documentos y cÃ¡lculos: no compra hardware, no crea cuentas cloud ni despliega servidores externos.

## Paso 10. Informe y sustentaciÃ³n

- [ ] Completar el [Ã­ndice del informe](INDICE_INFORME.md) con decisiones y evidencias de cada paso.
- [ ] Explicar la ejecuciÃ³n exclusivamente local y su diferencia con el despliegue hÃ­brido/cloud pedido por la guÃ­a.
- [ ] Auditar la [matriz de requisitos](REQUISITOS_Y_RUBRICA.md), separando lo probado, lo adaptado y lo pendiente.
- [ ] Aplicar [Normas de presentaciÃ³n](NORMAS_PRESENTACION.md): sin etiquetas internas, nombre de nuestra asignatura, versiones editoriales ni referencias a IA/asistentes en sistema, informe, diapositivas y capturas.
- [ ] Generar el informe PDF o DOCX final.
- [ ] Preparar mÃ¡ximo 10 diapositivas de alto contraste y guion de demostraciÃ³n.
- [ ] Ensayar matrÃ­cula, procesamiento distribuido, dashboards, escalado y fallo controlado.
- [ ] Comprobar que los integrantes pueden explicar sus decisiones y resultados.
- [ ] Revisar repositorio/respaldos y entregar en la plataforma educativa segÃºn el calendario del curso.

## Forma de trabajo en todos los pasos

- Actualizar bitÃ¡cora, decisiones, configuraciÃ³n y matriz junto con cada avance.
- Conservar cÃ³digo, SQL, datasets, salidas, logs, capturas y temporales; sin `.gitignore`.
- Respaldar datos modificados y comprobar que los archivos estÃ©n incluidos en Git y en el remoto al sincronizar.
- No marcar tareas terminadas por tener archivos de configuraciÃ³n sin haberlas ejecutado y probado.
- Documentar lÃ­mites del laboratorio sobre esta Ãºnica PC sin atribuirle disponibilidad de producciÃ³n.

No se fijan fechas ni horas de trabajo por paso: falta confirmar la fecha de entrega y la disponibilidad del equipo. Las tareas de diseÃ±o fÃ­sico e informe pueden avanzar en paralelo, pero las conclusiones de rendimiento deben basarse en pruebas reales.

## Pendientes administrativos

- [ ] Completar integrantes y fecha calendario de entrega; la guÃ­a solo indica sesiÃ³n 35, semana 18.
- [ ] Registrar expresamente cualquier indicaciÃ³n acadÃ©mica sobre la adaptaciÃ³n local que se reciba, sin suponerla de antemano.

## Fuera del alcance mÃ­nimo actual

Despliegue o contrataciÃ³n cloud, integraciÃ³n con INUDI real, pagos, alojamiento de videos, certificados, cohortes/reingresos y un LMS completo. AutenticaciÃ³n y otras ampliaciones solo se incorporarÃ¡n si se solicita ampliar el alcance del prototipo.

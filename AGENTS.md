# Instrucciones permanentes del proyecto

## Alcance y comunicación

- Este repositorio corresponde al proyecto final del curso Servicios Cloud. La guía principal es `Proyecto_Final_Indicaciones.pdf`.
- La propuesta académica es un prototipo de matrículas y análisis de actividad para una plataforma de cursos inspirada en INUDI Perú. No asumir acceso a su plataforma real ni modificar producción.
- Decisión vigente del usuario, 2026-12-07: ejecutar todo el sistema y sus servicios en esta única PC. No planificar una laptop, un segundo equipo ni distribución entre máquinas. No desplegar en proveedores cloud ni hosting externo, ni crear cuentas, créditos o recursos de nube para este proyecto salvo nueva instrucción explícita.
- Se mantiene GitHub para versionar y conservar todos los archivos del proyecto; esto no constituye un despliegue del sistema. Docker, Kubernetes, Spark y monitoreo se planifican como laboratorio local en esta PC, sujeto a medición de recursos.
- La guía original pide un prototipo híbrido/cloud. Conservar esa exigencia y documentar la adaptación local; no afirmar que redes locales equivalen a una VPC ni que el docente ya aceptó el cambio.
- Responder al usuario en español, de forma breve y concreta. Los detalles extensos deben guardarse en los documentos del repositorio.
- Decisión de presentación, 2026-12-07: las pantallas, textos del proceso, informe, diapositivas y capturas nuevas usarán identidad y lenguaje de INUDI Perú. No imprimir etiquetas de trabajo como «laboratorio local», «prototipo académico», nombre del curso Servicios Cloud, etapas, versiones del trabajo ni referencias a IA/asistentes o instrucciones entre nosotros. «Gestión académica» sí describe el dominio del sistema.
- Esas anotaciones, versiones técnicas, comandos y trazabilidad se conservan en documentación interna/configuración/bitácora, sin copiarlas a los entregables. Preservar materiales y evidencias históricas; no reutilizar capturas antiguas con esas etiquetas en los documentos de entrega. El informe debe describir con términos técnicos neutros el entorno realmente ejecutado, el origen de los datos y las limitaciones; no fingir producción, datos reales de INUDI o despliegue cloud.
- Aclaración vigente del usuario, 2026-12-07: no realizar tareas de integrantes, fecha de entrega ni ensayo de demostración, ni mostrarlas como pendientes del sistema, pruebas o informe. No confundirlas con las marcas horarias técnicas necesarias para identificar mediciones y respaldos. Conservar la guía original y los registros históricos; registrar esta decisión solo en documentos internos y aplicar su alcance a las nuevas salidas.
- Distinguir siempre requisitos de la guía, propuestas, decisiones confirmadas y elementos pendientes. No presentar una propuesta de arquitectura o proveedor como obligación del docente.
- No generar sistemas adicionales ni infraestructura de pago sin una tarea que lo autorice. La documentación inicial no implica que la aplicación ya esté implementada.

## Conservar y versionar todo

- El usuario exige versionar el trabajo completo mediante Git: código, documentación, PDF, temporales, datos, respaldos, configuraciones locales portables, archivos ocultos de trabajo y binarios. La ejecución se realiza en una sola PC.
- No crear archivos `.gitignore`, ni siquiera vacíos o con solo comentarios. No generarlos en la raíz ni en los componentes del proyecto.
- No añadir exclusiones a `.git/info/exclude`, atributos de exportación o reglas similares sin una instrucción explícita posterior del usuario.
- No borrar temporales, datasets, respaldos o archivos derivados por considerarlos prescindibles. Conservarlos y registrarlos. Una petición de análisis no autoriza su limpieza posterior.
- Conservar el material original y sus nombres. Las copias transformadas o extraídas deben guardarse junto al trabajo, por ejemplo en `tmp/`.
- Usar `.gitkeep` para conservar las carpetas vacías necesarias; Git no versiona directorios vacíos.
- Antes de un commit o una subida completa, ejecutar `git add -f -A -- .` desde la raíz y `scripts/verificar-versionado.ps1`. La auditoría debe detectar incluso archivos ocultos o ignorados por configuración global o de subcarpetas.
- No confundir un commit local con una subida. Comprobar que el commit exista en el remoto cuando la tarea incluya sincronizar.
- Si un límite del alojamiento bloquea un archivo, resolverlo mediante un mecanismo versionado como Git LFS. No omitirlo silenciosamente.
- No modificar configuraciones globales de Git ni reemplazar remotos o historial existentes para facilitar una sincronización.

## Datos, configuración y recuperación local

- Desde el paso 5, el modo Kubernetes usa `scripts/kubernetes_local.py` y dos API en K3s/k3d; PostgreSQL principal continúa en Compose. No iniciar simultáneamente la API Compose en 8010 ni crear otra base de negocio. Los scripts de inicio/parada/versionado contemplan este modo.
- Usar el kubectl del nodo mediante el script del proyecto; conservar los perfiles Minikube y kubeconfig/contextos globales existentes. Los logs por pod están en `datos/logs/kubernetes/` y el estado/exportaciones en `evidencias/kubernetes/`.
- Desde el paso 7, Prometheus/Grafana/Blackbox se operan con `scripts/monitoreo_local.py`. El inicio Kubernetes los inicia; el cierre los exporta/detiene. Spark pausa también monitoreo y lo reanuda al volver a Kubernetes. No arrancar Spark junto con esos servicios sin nueva medición.
- Antes de sincronizar, exportar monitoreo mediante el script: detener servicios, archivar TSDB/WAL y SQLite completos en `datos/respaldos/monitoreo/` y reanudar. No copiar sus archivos físicos mientras escriben ni dejar su única copia en los volúmenes. El sincronizador integra ese respaldo; conservar también copias independientes y sus archivos finales.
- La credencial de lectura de Kubernetes se genera desde los manifiestos y se entrega por stdin a tmpfs de Prometheus; no imprimirla ni exportar su valor a archivos. No hay archivos host excluidos por esta regla. Las credenciales ficticias de Grafana, configuración, CA pública, paneles, respaldos y datos de prueba sí se versionan.
- Desde el paso 8, operación normal con dos API; `scripts/escalado_local.py` aplica política Prometheus entre dos y tres solo mientras se ejecuta. No afirmar que existe HPA o un controlador residente. El ensayo `scripts/probar_carga_local.py` pausa Grafana, conserva Prometheus/Blackbox, inyecta un fallo de pod sin estado y reanuda Grafana al finalizar.
- Antes de ensayar, guardar protocolo/parámetros y márgenes de recursos; conservar también intentos abortados sin rebajar retrospectivamente criterios. Conservar nuevas matrículas ficticias, SQL, HTTP, muestras, decisiones y figuras. Distinguir capturas reales de gráficos elaborados con datos y registrar cualquier cambio de aplicaciones durante la medición.

- Emplear datos simulados para el prototipo. Preparar configuración de desarrollo portable y documentada, con credenciales de prueba cuando sean necesarias.
- No dejar la única copia de información necesaria en un volumen Docker, servicio remoto, carpeta externa al repositorio o base de datos local.
- Antes de dar por terminada una funcionalidad con persistencia, implementar y verificar la exportación a `datos/respaldos/` y la restauración en una base o entorno local independiente dentro de esta PC, sin sobrescribir los datos de trabajo. Integrar después esa exportación en el cierre de sesión y documentar su ejecución.
- Una base de datos en ejecución no se respalda copiando a ciegas sus archivos físicos. Usar un volcado lógico o una copia consistente según el motor.
- Actualizar el esquema mediante `scripts/migrar_base_datos.py` y SQL numerados. No editar un SQL ya aplicado ni reinicializar el volumen para introducir tablas nuevas; conservar datos y respaldar antes de migrar.
- Mantener las restricciones de negocio en PostgreSQL: correo de alumno normalizado y único, y matrícula única por alumno/curso. Las comprobaciones de la API por sí solas no sustituyen esas restricciones ante concurrencia.
- Cuando exista base de datos, ninguna sincronización completa debe declararse terminada sin incluir un respaldo actualizado o dejar explícito que los datos no cambiaron y qué respaldo se validó.
- Mantener rutas relativas a la raíz y variables de entorno; evitar dependencias de `D:\` o de una ruta particular de un equipo.
- Las credenciales reales de nube deben obtenerse del gestor de credenciales o del entorno autorizado del equipo, sin introducirlas como datos de prueba ni publicarlas en el repositorio.

## Recuperación desde un clon completo

- Exigencia confirmada el 2026-12-08: otra persona debe poder clonar y levantar su copia con los datos conservados. La ejecución y verificaciones actuales siguen en esta única PC; esto no autoriza un clúster repartido ni despliegue cloud.
- Excepción explícita posterior del usuario, 2026-12-08: no subir las imágenes Docker completas por su peso; descargarlas. Esta excepción solo afecta las capas de contenedores, no el SQL, datos, respaldos, seis discos ext4, TSDB/WAL/SQLite, PDF ni otros archivos. No crear `.gitignore` ni omitir datos. No volver a añadir los tar/gzip de imágenes de contenedor al repositorio sin nueva petición.
- Leer `docs/LEVANTAR_DESDE_CLON.md`. Desde la raíz: `python -B scripts/preparar_clon.py verificar` y, con Docker Desktop Linux iniciado e Internet, `python -B scripts/preparar_clon.py iniciar`. Descarga ocho imágenes públicas fijadas por digest, construye API/cuotas desde sus Dockerfile y fuentes, restaura discos faltantes e inicia Kubernetes/monitoreo. Perfil comprobado: Windows x64, Python 3.11+, Docker Linux/amd64 y al menos 3.5 GiB visibles en Docker.
- La rama `codex/archivo-local-imagenes-20261208` conserva solo en esta PC los dos commits no publicados del intento pesado. No subir esa rama ni usar `push --all`: contiene las capas exceptuadas. La publicación del paquete descargable debe avanzar desde el commit remoto vigente, sin force push ni pérdida del historial remoto.
- Conservar el manifiesto ligero `datos/imagenes-docker/manifest.json`, las fuentes y dependencias fijadas. `python -B scripts/imagenes_docker.py preparar` prepara las imágenes; `verificar` valida sus referencias y contextos sin requerir Docker. El sincronizador comprueba el manifiesto y no exporta capas Docker.
- No prometer un inicio sin Internet ni imágenes propias idénticas byte por byte: las recetas construyen el mismo código, pero sus identificadores pueden cambiar. Se preservan los registros de negocio; CPU/RAM/latencia, pods, IP, tokens y marcas horarias nuevas dependen de la ejecución. No afirmar otra arquitectura/OS como probada.
- Otro checkout en el mismo motor comparte nombres de contenedores/volúmenes. No reutilizar un controlador con bind mounts de otra carpeta ni eliminar volúmenes para forzarlo. Las pruebas desde un clon deben usar destinos independientes, conservar sus resultados y diferenciar una copia en esta PC de otra PC física.

## Registrar las futuras anotaciones

- Actualizar `docs/BITACORA.md` en cada sesión que modifique archivos, configuraciones, infraestructura, datos o resultados del proyecto.
- Registrar decisiones y su estado en `docs/DECISIONES.md`.
- Actualizar `docs/ESPECIFICACIONES.md` si cambia el alcance; `docs/ARQUITECTURA.md` si cambian componentes o conexiones; `docs/CONFIGURACION.md` si cambian parámetros, servicios, puertos, dependencias o comandos.
- Mantener `docs/PLAN_DE_TRABAJO.md`, `docs/REQUISITOS_Y_RUBRICA.md` y `docs/INDICE_INFORME.md` alineados con el avance real.
- Guardar capturas, mediciones, logs y comandos de prueba en `evidencias/`; enlazarlos desde la bitácora y la matriz de requisitos.
- No marcar como implementado, probado, respaldado, gratuito o desplegado lo que todavía no se haya comprobado. No fabricar resultados o evidencias.
- Ejecutar verificaciones proporcionales al cambio. Para documentación, revisar enlaces, coherencia, estado de Git y cobertura de archivos; no crear pruebas que simplemente repitan la documentación.

## Discos y red acotados

- Preparar `scripts/cuotas_local.py preparar` antes de iniciar los servicios. Discos ext4 fijos en Docker; abortar si un loop reservado está ocupado por otro origen. Conservar volúmenes anteriores. No iniciar el nodo con logs sobre una carpeta ordinaria: verificar marcador y dispositivo real.
- El sincronizador archiva imágenes completas con todos los consumidores detenidos y discos desmontados, además de SQL, logs y monitoreo. Nunca comprimir una imagen de PostgreSQL montada/activa. Mantener `datos/respaldos/cuotas/ultimo.json` y verificar las huellas de compresión/original.
- Spark usa el disco de 1 GiB; preparar y exportar cada ejecución al repositorio, incluidos temporales. Su tmpfs requiere `exec` para bibliotecas JNI; no atribuir esa excepción a los servicios web.
- Capturas: usuario autorizó Playwright sin interfaz únicamente en Grafana `http://127.0.0.1:3010` y Spark UI `http://127.0.0.1:18080`. No extender esa autorización a otras direcciones.

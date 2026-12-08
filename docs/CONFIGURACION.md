# Registro de configuración

Documento interno de mantenimiento. API 0.6.1 con cuatro pantallas, Kubernetes y procesamiento Spark por turnos. Todo se ejecuta en esta PC, sin aprovisionamiento cloud. Ver [analítica](ANALITICA_Y_REPORTES.md), [Kubernetes](KUBERNETES_LOCAL.md) y [presentación](NORMAS_PRESENTACION.md).

## Configuración conocida

| Elemento | Valor o estado |
| --- | --- |
| Repositorio | `https://github.com/wsucari/servicios_cloud_final.git` |
| Rama de trabajo actual | `main` |
| Fechas del proyecto | Registrar con zona `America/Lima`. |
| Contexto empresarial | Prototipo académico de matrículas y análisis de actividad inspirado en INUDI Perú. |
| Datos | Simulados y reproducibles. |
| Directorio del sistema | `sistema/`; API en `sistema/api/`. |
| Infraestructura | `infraestructura/`. |
| Datasets y resultados | `datos/datasets/` y cortes analíticos en `datos/analitica/<ejecucion>/`. |
| Respaldos portables | `datos/respaldos/`. |
| Logs | `datos/logs/api.jsonl`; no se incluyen las sondas periódicas `/health` y `/ready` como actividad académica. |
| Temporales | `tmp/`; se conservan y se versionan. |

## Tecnologías y estado

| Capa | Tecnología | Estado o pendiente |
| --- | --- | --- |
| Interfaz | HTML/CSS/JavaScript en `sistema/api/app/static/` | Cursos, alumnos, matrículas y reportes; sin dependencias externas. Identidad INUDI Perú sin notas internas. |
| API | FastAPI 0.165.1, Uvicorn 0.55.0, Python 3.11.18 en contenedor | API 0.6.1: añade consulta de reportes; encabezado/registro de instancia conservados. No publica Swagger/OpenAPI ni versiones. |
| Base de datos | PostgreSQL 16.16, cliente psycopg 3.3.9 | Cursos, alumnos y matrículas; respaldo/restauración y secuencias verificados. |
| Validación de correo | email-validator 2.4.0 y dnspython 2.9.2 | Utilizados por EmailStr; no hay envío de correos ni integración con cuentas reales. |
| Contenedores | Docker Engine 29.8.0 y Compose 5.5.1 en esta PC | PostgreSQL/seguimiento en Compose y API en Kubernetes; Spark por turnos. |
| Orquestación | K3s 1.37.3+k3s1 / k3d 5.9.0 | Un nodo 2 CPU/2.5 GiB, dos API de 192 MiB, proxy 64 MiB; balanceo, aislamiento, sustitución y reinicio comprobados. |
| Procesamiento | Apache Spark/PySpark 3.5.10, Java 17, Python 3 | Master + 2 Workers y driver; ocho particiones, caché MEMORY_ONLY y entradas/salidas compartidas. Perfil por turnos, detalles abajo. |
| Métricas | Prometheus 3.16.0, Blackbox 0.30.0 y prometheus-client 0.26.0 | Scrape 15 s/timeout 5 s; seis objetivos, TSDB y restauración probados. |
| Dashboards | Grafana OSS 13.3.2 | Diez paneles; consultas y capturas reales revisadas. Discos y tasas según [cuotas](CUOTAS_DISCO_Y_RED.md). |
| Despliegue externo | Fuera del alcance vigente | No crear cuentas/créditos, hosting ni recursos cloud. |
| Aprovisionamiento | Compose y YAML de Kubernetes local implementados | Archivos declarativos versionados; no aprovisionamiento en un proveedor. |

## Entorno local ejecutable

- Archivo: `config/local.env`, con credenciales ficticias de desarrollo versionadas.
- Proyecto Compose: `inudi-local`.
- Entrada: `http://127.0.0.1:8010`; el puerto 8000 estaba ocupado por otro proceso y se conservó.
- Pantallas: `/` con vistas `#cursos`, `#alumnos`, `#matriculas`, `#reportes`; recursos: `/assets/`; resumen JSON: `/api/v1`. Salud: `/health`; disponibilidad del esquema: `/ready`; rutas de negocio: `/api/v1/cursos`, `/api/v1/alumnos`, `/api/v1/matriculas`, `/api/v1/reportes`. `/docs`, `/redoc` y `/openapi.json` deshabilitados. Ver [API](API_LOCAL.md) y [Pantallas](INTERFAZ_LOCAL.md).
- Base: `inudi_matriculas`; usuario local de prueba: `inudi_local`. La contraseña ficticia está en `config/local.env`.
- PostgreSQL escucha solo en la red interna Docker, sin publicar 5432 al host.
- Redes Compose: `entrada` y `datos`; `datos` tiene `internal: true`. Es aislamiento local, no una VPC de proveedor. La diferencia con la guía se registra en la matriz de requisitos.
- Cuotas en modo Compose alternativo: API 0.5 CPU/256 MiB; en el modo Kubernetes activo, cada API 0.4 CPU/192 MiB (request 100m/96 MiB), dos réplicas. PostgreSQL conserva 1 CPU/512 MiB. Cuotas de almacenamiento/red siguen pendientes; la política de escalado acotada está definida en el paso 8.
- Volumen actual: `inudi-cuota-postgres`, subdirectorio `data/`; original `inudi-local-postgres` conservado; inicialización nueva: `infraestructura/local/postgres/001_catalogo.sql`. Actualización sin reiniciar datos: `infraestructura/local/postgres/migraciones/002_alumnos_matriculas.sql`.
- Imagen API: `inudi-matriculas-api:0.6.1`. Bases Python/PostgreSQL fijadas por digest; K3s y herramienta en `config/kubernetes/local.json`. Referencias históricas conservadas y estado actual en `evidencias/kubernetes/`.
- Interfaz: 20 filas por página; consulta 21 para detectar página siguiente. Timeout HTTP de 15 segundos; sin reintento automático de escrituras. Fechas mostradas en America/Lima y filtros diarios UTC, etiquetados expresamente.
- Dependencias directas: `sistema/api/requirements.txt`; dependencias resueltas: `requirements.lock.txt`, aplicado como restricciones durante la construcción.
- Python en el host de esta PC: 3.11.9, utilizado solo para los scripts. Los scripts requieren Python 3.11 o posterior.

Desde la raíz:

```powershell
.\scripts\iniciar-local.ps1
python -B scripts/verificar_matriculas.py
python -B scripts/verificar_interfaz.py
python -B scripts/base_datos.py respaldar
.\scripts\detener-local.ps1
```

`iniciar-local.ps1` espera healthchecks, conserva el volumen existente y restaura el respaldo cuando no hay volumen. Después ejecuta las migraciones y actualiza la API. La restauración aplica SQL en una transacción y verifica SHA-256. Además de las pruebas en otra base del mismo servidor, el paso 4 comprobó contenedores, redes y volumen nuevos, sin alterar el entorno principal; no se reinstaló Docker ni el sistema operativo.

## Recursos y perfil de recuperación verificados

- PC: i5-10400, 6 núcleos/12 hilos, 7.83 GiB RAM física; Docker/WSL2 con 3.74 GiB visibles y cgroup v2. Cinco muestras de Windows libre: 535.70–550.90 MiB. Disco del repositorio D: con 183.04 GiB libres; C: con 12.35 GiB. Son observaciones fechadas, no reservas permanentes.
- API: `memory.max=268435456`, `cpu.max=50000 100000`, `pids.max=100`. PostgreSQL inspeccionado con 512 MiB/1 CPU/100 PIDs. No hay cuotas configuradas de espacio por volumen, IOPS o tasa de red.
- Red: API publica solo localhost:8010; PostgreSQL sin puerto host en `datos` interna. DNS/TCP permitido desde API y bloqueado desde una sonda en `entrada` solamente.
- Copia de recuperación: `infraestructura/recuperacion/compose.yaml`, proyecto/volumen nuevos por ejecución, puerto predeterminado localhost:8011 (alternativo mediante `--puerto`), mismas cuotas que el principal, redes independientes y `restart: "no"`.
- `scripts/verificar_recuperacion_local.py` genera `datos/recuperacion/<ejecucion>/recuperacion.env`, con credenciales ficticias y rutas relativas; pausa el principal, respalda/restaura la copia, prueba sus operaciones, la exporta y detiene, y reanuda el principal. No borra contenedores/volúmenes.
- Modos Compose, ensayo y reposo del paso 4 en [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md). Spark se ejecuta con Kubernetes/API pausados. Aplicación más monitoreo medidos conjuntamente; Spark por turnos, sin probar la pila simultánea completa.

## Kubernetes activo desde el paso 5

- Nombre `inudi`; nodo `k3d-inudi-server-0`, proxy `k3d-inudi-serverlb`, namespace `inudi`. Sin nodos agentes. k3d/CLI y manifiestos están versionados; kubectl se ejecuta dentro del nodo, sin modificar el contexto global ni Minikube.
- Entrada localhost:8010 al NodePort 30080 y API Kubernetes localhost:6550. PostgreSQL conserva Compose y su volumen; API Compose detenida mientras el clúster atiende.
- Cada API: requests 100m/96 MiB, limits 400m/192 MiB, raíz de solo lectura, usuario 1000 y sin token de ServiceAccount. Startup `/health`, readiness `/ready`, liveness `/health`; preStop 3 s y terminación 15 s.
- ResourceQuota y NetworkPolicy en `infraestructura/kubernetes/aplicacion.yaml`; Secret ficticio, EndpointSlice y permiso de PostgreSQL se recalculan en `config/kubernetes/conexion-generada.json`.
- Logs por pod en disco ext4 de 64 MiB montado en `/var/inudi/cuotas/api`; exportación a `datos/logs/kubernetes/`. API limitada a 5 Mb/s por sentido y 48 MiB efímeros por pod. No se impuso cuota de IOPS ni PIDs por pod.
- Medición de tres muestras: 685.44–687.07 MiB entre nodo (incluye pods), proxy y PostgreSQL; Windows libre 765.4–786.1 MiB. No implica capacidad para Spark/monitoreo simultáneos.

```powershell
python -B scripts/kubernetes_local.py iniciar
python -B scripts/kubernetes_local.py estado
python -B scripts/verificar_kubernetes_local.py
```

El cierre general `scripts/detener-local.ps1` exporta/detiene Kubernetes antes de PostgreSQL. `scripts/sincronizar.ps1` también exporta el estado si el clúster está activo. Ver comandos para volver a Compose y límites en [Kubernetes local](KUBERNETES_LOCAL.md).

```powershell
.\scripts\revisar_recursos.ps1
python -B scripts/verificar_recuperacion_local.py
```

## Esquema, integridad y migraciones

- Tablas de negocio: `cursos`, `alumnos`, `matriculas` y `analisis_ejecuciones`; registro técnico `esquema_migraciones`.
- `alumnos_email_unico`: unicidad del correo normalizado. Check adicional exige minúsculas y ausencia de espacios exteriores.
- `matriculas_alumno_curso_unico`: unicidad del par alumno/curso. Claves foráneas impiden referencias huérfanas.
- Fechas de registro/matrícula: `timestamptz`; JSON y filtros diarios en UTC. Estado de matrícula: `ACTIVA`.
- Las consultas de alumnos/matrículas tienen límite de 50 por defecto y máximo 100.
- `scripts/migrar_base_datos.py` registra archivo y SHA-256 en `esquema_migraciones`. Hace respaldo antes de cambios y aplica SQL bajo transacción y bloqueo asesor.
- Una migración aplicada no se edita: los cambios se escriben como un nuevo SQL numerado. La repetición con el mismo checksum no vuelve a crear tablas ni reinicia datos.
- Verificación manual con PostgreSQL iniciado: `python -B scripts/migrar_base_datos.py`.
- Migración 003: catálogo con códigos INV-001, GPR-001 y ADT-001; normaliza etiquetas en los alumnos generados anteriores sin cambiar IDs ni relaciones. Migración 004: resultados JSONB con corte, referencia única, origen y fecha de publicación. Ambas se aplican sin reinicializar el volumen ni editar SQL anteriores.
- `/ready` comprueba también la tabla de resultados, además de las de alumnos/matrículas y la conexión.

## Perfil Spark por turnos

- Configuración: `config/spark.env` e `infraestructura/spark/compose.yaml`. Imagen `apache/spark:3.5.10-java17-python3@sha256:f1110dcf657da69b714af4c5aa91655f966570f0bd4c3c78e5ea31163b47bb3c`.
- Master 0.25 CPU/256 MiB, cada Worker 0.75 CPU/896 MiB (ejecutor de 512 MiB/un núcleo), driver 0.75 CPU/768 MiB (heap de 512 MiB). Límite 320 PIDs por contenedor; Java ve dos procesadores, AQE deshabilitado para evitar pools adicionales en esta PC. Son límites, no reservas ni consumo medido.
- Red `inudi-analitica_analitica` interna sin puertos host. Master 7077/UI 8080, Worker UI 8081 y driver UI 4040 solo dentro de esa red. Las interfaces técnicas no se insertan en la aplicación.
- Entradas/salidas/eventos en `datos/analitica/`; temporales de ejecución y trabajo de Workers en `tmp/spark/`, montados en los contenedores. Código en `sistema/analitica/`.
- Ejecutar `python -B scripts/procesar_analitica.py`: respalda, pausa API/Kubernetes, congela el corte, procesa con Master/dos Workers, valida contra referencia Python, publica únicamente el corte operativo en PostgreSQL, respalda/restaura y reanuda el modo de aplicación inicial. Durante el cálculo no se atienden matrículas. No lanzar dos ejecuciones a la vez.
- Escenario de carga separado: semilla 20261207, 100 000 matrículas y 200 000 solicitudes; no se importa como alumnos/matrículas ni se muestra como actividad operativa.
- El botón Actualizar de Reportes consulta el último corte publicado; no inicia Spark. Cada nuevo cálculo genera otra carpeta y conserva las anteriores, incluidos intentos fallidos. Evidencias y límites en [Analítica y reportes](ANALITICA_Y_REPORTES.md).

El verificador de etapa 2 crea/conserva datos ficticios y guarda cada ejecución en JSON. Se probaron duplicados con ocho solicitudes simultáneas, rechazos SQL directos, idempotencia de la migración y restauración de datos/secuencias. No se ejecuta una limpieza posterior.

## Incidencia registrada

FastAPI 0.165.1 con OpenTelemetry API 1.46.0 produjo inicialmente HTTP 500 en su telemetría nativa por una firma incompatible de `get_logger`. En esta etapa se desactivó esa telemetría mediante `telemetry={"tracing": false, "metrics": false, "logs": false}`. Los logs propios siguen activos; el paso 7 añade instrumentación prometheus-client independiente de la telemetría nativa deshabilitada. Se conserva el error en `evidencias/local/incidencia-fastapi-telemetria.txt`.

## Parámetros que deben anotarse al implementar

- Versiones exactas de runtimes, dependencias, imágenes y herramientas.
- Comandos para instalar, construir, iniciar, detener y verificar cada componente.
- Puertos internos, entradas localhost, rutas, DNS y reglas de acceso entre contenedores de esta PC.
- Cuotas y reservas de CPU, RAM, almacenamiento y red; mecanismo usado para aplicarlas.
- Ubicación lógica de los datos, volúmenes, objetos y resultados.
- Cadena de conexión de desarrollo portable, con credenciales de prueba cuando corresponda.
- Semilla, cantidad de registros, esquema y versión del dataset.
- Réplicas mínimas/máximas, métricas, umbrales y tiempos de escalado.
- Frecuencia y retención de métricas y procedimiento de acceso a interfaces de monitoreo.
- Fallo ensayado, objetivo de recuperación y recursos necesarios.
- Capacidad y consumo efectivos de esta PC, perfiles de ejecución y costos estimados del laboratorio. Los precios cloud solo se consultarán para el cuadro comparativo teórico, sin contratar servicios.
- Cómo exportar, identificar, restaurar y validar la base de datos en un entorno independiente dentro de esta PC.

## Reglas de portabilidad

Las configuraciones de desarrollo necesarias se guardarán en `config/` o en el componente correspondiente y se versionarán. Usar rutas relativas y variables de entorno. No depender de una unidad, un nombre de usuario o una carpeta particular de la PC.

No se necesitan credenciales de proveedores cloud para el alcance vigente. La autenticación existente de GitHub sigue limitada a sincronizar archivos. No registrar valores secretos en la documentación.

Los cambios de configuración deben enlazarse desde [Bitácora](BITACORA.md) y, si cambian una decisión de diseño, desde [Decisiones](DECISIONES.md).

## Monitoreo desde el paso 7

Configuración e imágenes fijadas en `config/monitoreo/`, Compose/RBAC en `infraestructura/monitoreo/`. Prometheus 0.30 CPU/192 MiB/80 PIDs; Grafana 0.50 CPU/256 MiB/100 PIDs; Blackbox 0.10 CPU/32 MiB/40 PIDs. APIs conservan cuotas. Entradas loopback 9090/3010; métricas API 9000 interno. Scrape 15 s/timeout 5 s, retención 24 h/128 MB de bloques y WAL 16 MB; no es cuota dura de disco. TLS verificado y RBAC de lectura; token regenerable en tmpfs, sin archivo host. Viewer en loopback, versiones ocultas, credenciales ficticias en local.env. Inicio/cierre Kubernetes y sincronizador exportan TSDB/WAL y SQLite con servicios detenidos; Spark pausa seguimiento. [Comandos, recursos, pruebas y límites](MONITOREO_LOCAL.md).

## Perfil de carga y escalado del paso 8

`config/pruebas/carga.json`: 12 solicitudes/s, concurrencia máxima 8, timeout 3 s; fases 20/60/90/75/135 s. Política Prometheus GET [1m]: subir sobre 6/s durante 15 s, bajar bajo 1/s durante 45 s, enfriamiento 60 s; mínimo 2/máximo 3. Windows mínimo 512 MiB para crecer y 384 MiB para continuar; nodo máximo observado permitido 2048 MiB. Criterios: <=1 % errores, p95 <=1000 ms, >=90 % de envíos y recuperación <=60 s.

`scripts/probar_carga_local.py` pausa Grafana, prueba una matrícula concurrente, lee, escala, elimina un pod, compara datos y restaura SQL; reanuda Grafana y deja dos réplicas al cerrar. `escalado_local.py --segundos 300` ejecuta solo política acotada; no lanzar simultáneamente. `graficar_pruebas.py` usa Matplotlib fijado en `config/pruebas/requirements-graficos.txt`, caché local en `tmp/graficos/`; exporta PNG/SVG sin versiones editoriales. [Resultados, capturas y límites](PRUEBAS_CARGA_Y_RECUPERACION.md).

## Cálculo documental del paso 9

Parámetros y presupuestos editables: [config/diseno/escenario.json](../config/diseno/escenario.json). Moneda USD, horizonte 36 meses, 730 h/mes, crecimiento 30 % anual, región de referencia East US. Tarifa eléctrica USD 0.18/kWh y costos por cotizar son hipótesis, no configuración activa del sistema.

```powershell
python -B scripts/calcular_diseno.py
python -B scripts/graficar_diseno.py
```

El primer comando solo lee archivos y genera JSON/tablas Markdown en `datos/diseno/`; no consulta cuentas ni aprovisiona recursos. Consume las respuestas públicas archivadas en `tmp/diseno/`. El segundo usa la misma dependencia Matplotlib fijada en `config/pruebas/requirements-graficos.txt` y genera cuatro PNG/SVG en `evidencias/diseno/figuras/`. No se instala software adicional ni se requieren credenciales cloud. [Fuentes](FUENTES_DISENO.md), [resultados](../datos/diseno/TABLAS.md).

Las capacidades, direcciones, puertos y equipos empresariales son propuestas; **no aplicarlos sobre Docker/Kubernetes local**. La configuración realmente ejecutada permanece en sus directorios anteriores. Para ampliar el horizonte de 36 meses se deben revisar crecimiento y reposiciones; el cálculo rechaza un periodo distinto sin esa revisión.

## Revisión previa a los entregables

API/imagen interna 0.6.1: `icon-refresh` identifica el símbolo SVG y `refresh` el botón; el evento ya no selecciona un identificador duplicado. Imagen reconstruida/importada y dos réplicas actualizadas, sin cambiar cuotas ni migraciones. El texto público no muestra esta referencia técnica. Compose de recuperación usa la misma imagen actual.

Grafana aprovisiona cada 30 s: disponibilidad rojo 0/verde 1, réplicas rojo 0/amarillo 1/verde >=2, p95 verde <0.8 s/amarillo 0.8–<1 s/rojo >=1 s. Sin muestras se etiqueta expresamente; CPU es porcentaje de un núcleo. No hay notificación ni reglas de alerta por este ajuste. Diez consultas, archivo servido y geometría declarada comprobados por API; renderizado y [capturas reales](../evidencias/capturas/README.md) comprobados posteriormente.

`python -B scripts/revisar_preentrega.py` comprueba datos, código servido, rutas, entradas inválidas, archivos Spark/carga y diez consultas de Grafana sin crear datos de negocio. Conserva resultados en `evidencias/revision-previa/`. No sustituye la prueba de carga, fallo o inspección visual. [Revisión y pendientes](REVISION_PREVIA_AL_INFORME.md).

## Actualización de cuotas y capturas

Las menciones anteriores a capturas pendientes describen el estado histórico. Ahora están [capturadas y revisadas](../evidencias/capturas/README.md). Se usan [discos de capacidad fija y cuotas de red](CUOTAS_DISCO_Y_RED.md), con exportación de logs/artefactos y respaldo de imágenes consistente integrado en el sincronizador. Mantener operación por turnos; no ejecutar directamente Compose sin preparar los dispositivos.

## Composición de la presentación

Los PDF finales proporcionados por el usuario están en `entregables/informe/Informe - Proyecto Final.pdf` y `entregables/presentacion/Diapositivas - Proyecto Final.pdf`. El informe tiene 48 páginas; las diapositivas, diez. Conservar sus bytes originales; la revisión no autoriza a sobrescribirlos con una regeneración.

`python -B scripts/presentacion_inudi.py` genera diez páginas 16:9 en `entregables/presentacion/Diapositivas - Proyecto Final.pdf`, usando las ocho imágenes originales y texto nativo. Dependencias verificadas en [requirements de presentación](../config/presentacion/requirements.txt): ReportLab, Pillow y pypdf. Usa Arial de Windows y recurre a Vera de ReportLab si no está disponible; no depende de una ruta de proyecto particular.

El PDF se importó mediante la conexión de Canva como presentación. [Enlace, revisión, fuentes y límites](PRESENTACION_CANVA.md). No inicia Docker ni modifica la aplicación o la base de datos. El PDF de diapositivas no sustituye la maquetación del informe.

## Arranque con imágenes y datos del clon

[Procedimiento completo](LEVANTAR_DESDE_CLON.md). `scripts/imagenes_docker.py preparar|verificar` usa el manifiesto ligero: descarga ocho imágenes públicas por digest y construye API/cuotas desde las fuentes. No se exportan capas completas ni se suben a Git, por excepción explícita posterior del usuario. `preparar --reconstruir --descargar` consulta nuevamente los registros y construye sin caché; no borra imágenes ni datos existentes.

`python -B scripts/preparar_clon.py verificar` revisa el paquete sin iniciar servicios. `python -B scripts/preparar_clon.py iniciar` descarga/construye las imágenes y después usa `kubernetes_local.start(rebuild=False)`. Alternativa Compose: `--modo compose`. También existen `kubernetes_local.py iniciar --sin-reconstruir` e `iniciar-local.ps1 -SinReconstruir`; los inicios normales conservan la reconstrucción anterior.

El controlador de cuotas comprueba que sus bind mounts correspondan a este checkout. No se cambia WSL, Minikube, kubeconfig ni configuraciones globales de Git. El sincronizador valida referencias/contextos antes de forzar el índice; conserva todos los datos, discos, respaldos y archivos de trabajo.

En la verificación del clon se identificó que el segmento de bloques predeterminado de Prometheus 3.16 es de 512 MiB, mayor que los aproximadamente 487 MiB útiles del disco nominal de 512 MiB. Se fija `--storage.tsdb.max-block-chunk-segment-size=16MB`, conservando cuota, retención y archivos anteriores. Una compactación posterior pasó sin errores; [diagnóstico y evidencia](../evidencias/portabilidad/monitoreo-ajuste/diagnostico.json), [verificación](../evidencias/portabilidad/monitoreo-ajuste/verificacion-despues.json). La fuente de ese valor se conserva en el registro y enlaza el código oficial.

El primer arranque frío de Grafana excedió la espera anterior de 150 s aunque luego respondió correctamente. El presupuesto acotado de inicio pasa a 300 s; no altera el criterio de recuperación de pod de las pruebas de carga ni sus mediciones. El fallo inicial y los logs se conservan.

El sincronizador usa `pack.threads=1`, `pack.window=0`, `pack.depth=0` y `gc.auto=0` solo en sus procesos Git para limitar memoria al subir archivos comprimidos grandes. No modifica configuración global ni excluye archivos. Los archivos de datos y respaldos comprimidos conservan su tratamiento binario. No se crean reglas de exclusión.

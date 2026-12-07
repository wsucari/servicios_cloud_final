# Paso 5: Kubernetes local en esta PC

Implementado y probado el 2026-12-07, America/Lima. Entrada del sistema: <http://127.0.0.1:8010/>. Kubernetes ejecuta dos réplicas de la API/interfaz; PostgreSQL sigue usando el volumen principal de Docker Compose. La API Compose queda detenida mientras Kubernetes atiende 8010.

## Distribución y recursos

Se eligió k3d 5.9.0 con K3s 1.37.3+k3s1, un único nodo servidor y ningún agente adicional. Se mantienen CoreDNS, kube-proxy y el controlador de NetworkPolicy; Traefik, ServiceLB, metrics-server, local-storage y Gateway API CRDs están desactivados para este piloto. El proxy pequeño de k3d publica los puertos locales y no es otro nodo Kubernetes.

El perfil Minikube `actividad11`, que estaba detenido, no se arrancó ni modificó. Se utiliza `kubectl` dentro del nodo K3s, con la misma versión del servidor; los comandos no cambian el kubeconfig/contexto global. Su SHA-256 se conservó: `026ef3ce3b62233d2f908e061e935374543810ca2ed0e0d0185db9702775721a`.

| Componente | Configuración comprobada |
| --- | --- |
| Nodo K3s y cargas contenidas en él | Máximo 2 CPU y 2.5 GiB RAM. Incluye las dos réplicas y CoreDNS. |
| Proxy de entrada k3d | Máximo 0.25 CPU, 64 MiB y 64 PIDs. |
| Cada réplica API | Solicita 100m CPU/96 MiB; límite 400m CPU/192 MiB. |
| PostgreSQL principal | Conserva 1 CPU/512 MiB/100 PIDs en Compose, sin puerto host. |
| Namespace `inudi` | ResourceQuota de solicitudes 600m CPU/384 MiB, límites 1500m CPU/768 MiB y hasta 5 pods no terminados. |

No se suman otra vez las memorias de los pods al límite del nodo: están dentro de él. Los límites máximos de nodo, proxy y PostgreSQL suman 3,136 MiB, frente a unos 3,829.5 MiB visibles en Docker. Son límites y no reservas, y no prueban capacidad de la pila futura.

[Tres muestras](../evidencias/kubernetes/recursos.json), sin generador de carga adicional: nodo con sus pods 627.7–629.1 MiB; proxy 12.61 MiB; PostgreSQL 45.13–45.36 MiB. Suma simultánea mostrada por Docker: 685.44–687.07 MiB. Windows libre durante esas muestras: 765.4–786.1 MiB; Linux `MemAvailable`: aproximadamente 2.32 GiB. No son medidas de consumo máximo ni el total de Windows/WSL.

El cgroup de una API confirmó `memory.max=201326592` y `cpu.max=40000 100000`. En la medición original no había cuota de disco/red. La actualización usa disco API de 64 MiB, 48 MiB efímeros por pod y TBF/IFB a 5 Mb/s. No se impuso límite de PIDs por pod ni IOPS; `pids.max` era `max` e `io.max` estaba vacío. [Pruebas actuales](CUOTAS_DISCO_Y_RED.md).

## Entrada, red y persistencia

El navegador llega a loopback:8010, el proxy de k3d lo envía al NodePort 30080 y el Service `matriculas` distribuye nuevas conexiones entre dos pods, sin afinidad de sesión. La API añade el encabezado `X-INUDI-Instancia` y el campo `instancia` en los logs para comprobar qué réplica atendió cada operación. La interfaz visual conserva sus pantallas.

PostgreSQL utiliza `inudi-cuota-postgres` (512 MiB), fuera del nodo Kubernetes; el volumen anterior `inudi-local-postgres` se conserva detenido. El nodo se conecta a la red Docker interna `inudi-local_datos`. Un Service sin selector y un EndpointSlice apuntan a su IP actual; el inicio los genera de nuevo a partir de `docker inspect`, sin publicar 5432 en Windows. No se creó otra base de negocio ni se reinicializaron tablas/migraciones.

Las NetworkPolicy deniegan ingreso/egreso por defecto en `inudi`; a la API le permiten HTTP 8000 de entrada, DNS hacia CoreDNS y salida a la IP concreta de PostgreSQL en 5432. Se comprobó que una sonda sin la etiqueta de la API no puede conectar a PostgreSQL, mientras las API sí consultan y escriben. Son políticas del laboratorio; no equivalen a una VPC ni restringen a quien administra Docker/Kubernetes.

El Deployment usa dos réplicas, startup/readiness/liveness probes, actualización gradual, tres segundos de preStop y 15 segundos de terminación. Liveness consulta el proceso; readiness comprueba el esquema en PostgreSQL. Los pods se ejecutan como usuario 1000, sin token de ServiceAccount montado, sin elevar privilegios y con raíz de solo lectura.

Los logs se escriben por pod en `datos/logs/kubernetes/<pod>.jsonl`, mediante un bind mount al nodo y un hostPath al pod. Permanecen después de eliminar una réplica o detener el nodo. Los datos de negocio se exportan lógicamente a `datos/respaldos/`; no se copian archivos físicos abiertos de PostgreSQL.

## Archivos y versiones

- `config/kubernetes/local.json`: nombre del clúster, cuotas, puertos y referencias fijadas.
- `infraestructura/kubernetes/aplicacion.yaml`: namespace, ResourceQuota, Services, Deployment y políticas base.
- `config/kubernetes/conexion-generada.json`: Secret con credenciales **ficticias**, EndpointSlice y permiso a la IP actual de PostgreSQL. El script lo recalcula al iniciar; aplicar una copia antigua por sí sola no actualiza una IP cambiada.
- `scripts/kubernetes_local.py`: inicio, parada, exportación, estado y acceso al kubectl interno. Conserva trazas de comandos, snapshots y eventos.
- `scripts/verificar_kubernetes_local.py`: balanceo, red, registro, reemplazo y respaldo/restauración; añade y conserva un alumno/matrícula ficticios por ejecución completa.
- `scripts/revisar_recursos.ps1`: detecta Compose o Kubernetes; guarda sus mediciones en carpetas distintas para no reemplazar la evidencia del paso 4.
- `herramientas/k3d/v5.9.0/`: binario Windows de la publicación oficial, licencia y checksums; binario incluido en Git. SHA-256: `49d0b9c796f5b8ba6f58a1dd5469e8b7b34bf9b6ce9078633eedb2789680a034`.
- Imagen K3s fijada: `rancher/k3s:v1.37.3-k3s1@sha256:80bfd663457d6bab8f12c97a6023bd681ceca2a3e9de8279e995665a33a2b956`. API/imagen de aplicación actual: `0.6.0`, construida con el Dockerfile/dependencias fijados e importada al nodo. El ensayo histórico del paso 5 utilizó 0.4.0. `imagePullPolicy: Never` evita buscar esa imagen local en un registro externo.

No hace falta un kubeconfig de administrador adicional: se ejecuta el cliente dentro del contenedor del nodo, usando la instalación existente de Docker. Las imágenes del runtime se reconstruyen/descargan desde sus referencias; Git conserva los archivos del proyecto, datos y binario auxiliar.

## Comandos de operación

Con Docker Desktop iniciado, desde la raíz:

```powershell
python -B scripts/kubernetes_local.py iniciar
python -B scripts/kubernetes_local.py estado
python -B scripts/kubernetes_local.py kubectl get pods -n inudi -o wide
.\scripts\revisar_recursos.ps1 -Muestras 3
```

El inicio exige al menos 3.5 GiB visibles en Docker para este perfil, mantiene PostgreSQL, genera respaldo y pausa la API Compose. Crea o reutiliza el clúster propio, configura red, importa la imagen, aplica recursos, espera las réplicas **y la entrada localhost**, y compara los datos antes/después. Ante un fallo intenta conservar el clúster detenido y devolver la entrada a Compose; no borra el nodo ni volúmenes.

Para dejar todos los servicios detenidos y respaldados:

```powershell
.\scripts\detener-local.ps1
```

Para volver al modo Compose, también necesario antes de repetir el ensayo independiente del paso 4:

```powershell
python -B scripts/kubernetes_local.py detener
.\scripts\iniciar-local.ps1
```

`iniciar-local.ps1` evita iniciar la API Compose cuando Kubernetes ya ocupa el puerto. `sincronizar.ps1` respalda PostgreSQL y exporta el estado del clúster si está activo, antes de incluir todos los archivos. La parada conserva nodos, volúmenes, SQL y logs; no se usan borrados del clúster ni `down -v`.

## Evidencias comprobadas

[Verificación completa](../evidencias/kubernetes/verificacion-actual.json): 51 respuestas HTTP con los estados esperados y encabezado de instancia, incluidos recursos de pantalla, registro, consulta y duplicados. Las 30 consultas de balanceo se repartieron **18/12** entre los dos pods.

La sonda aislada terminó correctamente al detectar bloqueo TCP hacia PostgreSQL. Se conservan su definición, salida y objeto terminado; el acceso positivo lo comprobaron las operaciones de las API.

Se guardó el log del pod `matriculas-777b97996-68bkt` antes de eliminarlo. El controlador lo sustituyó sin un despliegue manual; se observaron de nuevo dos réplicas listas a los **8.622 segundos**. Las diez consultas durante la sustitución respondieron HTTP 200. Filas y secuencias coincidieron antes/después; la matrícula creada siguió disponible y repetirla devolvió 409. Este tiempo incluye el intervalo de observación, no una promesa de disponibilidad.

Se exportó y restauró la base a una base independiente del mismo PostgreSQL y se compararon cuatro tablas y tres secuencias. Después pasaron nuevamente los **34 casos HTTP/SQL**, incluidas solicitudes concurrentes a través de Kubernetes y otra restauración. La sesión añadió cuatro alumnos y cuatro matrículas ficticios al principal: uno de cada uno del ensayo Kubernetes y tres de cada uno de la regresión. El principal terminó con **32 alumnos y 32 matrículas**; los datos de la copia aislada del paso 4 siguen separados.

También se comprobó la parada/reanudación del clúster y el cierre integrado de servicios, conservando datos y logs. Las trazas, estados y eventos están en `evidencias/kubernetes/`; las salidas de consola en `evidencias/local/etapa-05-*.txt`. Las ejecuciones fallidas previas se conservan y no se presentan como aprobadas.

Incidencias resueltas: descarga Python con cadena TLS no reconocida, resuelta usando el almacén de certificados de Windows sin desactivar verificación; limitación de mapeo de puertos con `--no-lb`, resuelta conservando el proxy estándar con cuotas pequeñas; entrada NodePort todavía no disponible justo después del rollout, resuelta esperando también `/ready` desde localhost antes de declarar listo el inicio.

## Límites y trabajo restante

Un solo nodo en una sola PC es un punto único de fallo físico. La sustitución de un pod demuestra reconciliación básica y continuidad en esa prueba; no completa el escalado, la carga ni las métricas del paso 8. R04 queda probado y R09 tiene evidencia parcial. El paso 6 comprobó [Spark/reportes](ANALITICA_Y_REPORTES.md) con Kubernetes pausado durante el cálculo y reanudado al terminar. Prometheus/Grafana funcionan junto a la aplicación con recursos medidos; Spark los pausa durante el cálculo. La pila simultánea completa no está probada; continúa el paso 8. Ver [Monitoreo](MONITOREO_LOCAL.md).

Fuentes técnicas: [k3d 5.9.0](https://github.com/k3d-io/k3d/releases/tag/v5.9.0), [creación de clúster](https://k3d.io/stable/usage/commands/k3d_cluster_create/), [requisitos K3s](https://docs.k3s.io/installation/requirements), [servicios de red K3s](https://docs.k3s.io/networking/networking-services) y [limitación de puertos sin proxy](https://github.com/k3d-io/k3d/issues/1201). La elección y las cuotas son decisiones del proyecto, no marcas impuestas por el docente.

## Actualización de cuotas y capturas

Las menciones anteriores a capturas pendientes describen el estado histórico. Ahora están [capturadas y revisadas](../evidencias/capturas/README.md). Se usan [discos de capacidad fija y cuotas de red](CUOTAS_DISCO_Y_RED.md), con exportación de logs/artefactos y respaldo de imágenes consistente integrado en el sincronizador. Mantener operación por turnos; no ejecutar directamente Compose sin preparar los dispositivos.

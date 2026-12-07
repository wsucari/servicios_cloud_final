# Monitoreo: operación, recursos y recuperación

Documento interno de mantenimiento del paso 7, 2026-12-07, America/Lima. El panel utiliza INUDI Perú y términos de los servicios, sin notas internas, asignatura, versiones editoriales ni referencias a IA. Aplicar [Normas de presentación](NORMAS_PRESENTACION.md) a las capturas de entrega.

## Acceso y operación

- [Panel de seguimiento](http://127.0.0.1:3010/d/inudi-servicios/inudi?kiosk), lectura sin iniciar sesión, únicamente en loopback. Incluye diez paneles: disponibilidad actual, réplicas, tráfico, p95, CPU/RAM por réplica, respuestas, latencia por operación, memoria de seguimiento y tiempo de comprobación.
- [Prometheus](http://127.0.0.1:9090/), interfaz técnica de consulta. No se incorpora al menú de matrículas.
- Administración Grafana de prueba: usuario `observador`, contraseña `InudiMetricas2026!`, definidos en `config/monitoreo/local.env`. No utilizar credenciales reales. Los paneles y la fuente de datos se aprovisionan desde archivos versionados.

Desde la raíz, con Docker Desktop y Kubernetes activos:

```powershell
python -B scripts/monitoreo_local.py iniciar
python -B scripts/monitoreo_local.py estado
python -B scripts/monitoreo_local.py exportar
python -B scripts/monitoreo_local.py detener
```

El inicio Kubernetes también inicia monitoreo. El cierre general respalda/detiene monitoreo antes de Kubernetes/PostgreSQL. El sincronizador exporta métricas/Grafana antes de `git add -f -A -- .`. La exportación pausa unos segundos el seguimiento; la aplicación puede seguir atendiendo matrículas. Spark pausa seguimiento y aplicación durante todo su cálculo, y reanuda ambos al finalizar. Esas interrupciones de observación no deben interpretarse como muestras de disponibilidad continua.

## Componentes y conexiones

| Componente | Configuración y límites |
| --- | --- |
| Prometheus 3.16.0 | 192 MiB, 0.30 CPU, 80 PIDs; GOMEMLIMIT 144 MiB, dos consultas simultáneas, timeout 15 s y 100 000 muestras por consulta. |
| Grafana OSS 13.3.2 | 256 MiB, 0.50 CPU, 100 PIDs; GOMEMLIMIT 200 MiB; complementos de fuentes no utilizadas deshabilitados y sin descargas automáticas. |
| Blackbox Exporter 0.30.0 | 32 MiB, 0.10 CPU, 40 PIDs; un proceso Go configurado para esta comprobación HTTP. Sin puerto host. |
| Instrumentación API | `prometheus-client==0.26.0`; servidor en puerto interno 9000 por réplica, separado de la interfaz de negocio. No se publica en NodePort ni en el host. |

Imágenes fijadas por digest en `config/monitoreo/local.env`. Compose en `infraestructura/monitoreo/compose.yaml`. Puertos host solo `127.0.0.1:9090` y `127.0.0.1:3010`; red interna de métricas, red de entrada para Grafana y red k3d para Prometheus/sonda. PostgreSQL sigue sin puerto host. No se montó el socket Docker en los servicios de monitoreo.

Prometheus descubre automáticamente los pods API mediante Kubernetes y recoge cada puerto 9000 a través del proxy autenticado del API server; no usa una dirección balanceada como si fuera una única réplica. La sustitución de pods se descubre por etiquetas/puerto/estado. ServiceAccount en `observabilidad`, Role/RoleBinding en `inudi`: lectura/listado/observación de pods y GET de `pods/proxy`, sin permisos de escritura ni acceso a secretos. TLS con CA pública y nombre de servidor verificado; no se desactiva la validación.

El manifiesto declara un Secret de token de la cuenta de servicio. Kubernetes genera su contenido; el script lo transfiere por stdin a tmpfs de Prometheus en cada arranque, sin imprimirlo, incluirlo en argumentos ni crear un archivo host. La declaración y procedimiento permiten regenerarlo en otra instalación, sin una credencial irreemplazable fuera del repositorio. La CA pública sí se conserva en `config/monitoreo/kubernetes-ca.crt`.

## Métricas y significado

Scrape cada 15 s, timeout 5 s. Seis objetivos observados: dos API, Prometheus, Grafana, Blackbox y comprobación del servicio. La comprobación HTTP exige `/ready` con código 200 y base conectada, desde Docker hacia el NodePort; no comprueba el navegador de Windows ni representa un SLA.

| Métrica/consulta | Qué mide |
| --- | --- |
| `up{job="api"}` | Éxito de recolección de cada réplica; no sustituye comprobar base de datos. |
| `probe_success{job="disponibilidad"}` | Resultado actual de HTTP y cuerpo de `/ready`; no porcentaje histórico de disponibilidad. |
| `inudi_base_disponible` | Última comprobación de conexión y esquema de PostgreSQL realizada por la API. |
| `inudi_contenedor_cpu_segundos_total` | CPU acumulada cgroup de cada API; `100 * rate(...[2m])` muestra porcentaje de un núcleo. |
| `inudi_contenedor_memoria_bytes` | Memoria cgroup de cada API; incluye categorías distintas de memoria residente del proceso. |
| `inudi_http_solicitudes_total` | Contador por método, plantilla de ruta y estado HTTP. |
| `inudi_http_duracion_segundos_*` | Histograma hasta generar la respuesta, no descarga completa de una respuesta en streaming. |
| `process_resident_memory_bytes` | Memoria residente de los procesos de Prometheus/Grafana/Blackbox. |

No se etiqueta con alumno, correo ni ID de URL. Se usan plantillas como `/api/v1/alumnos/{alumno_id}`; rutas desconocidas comparten una etiqueta. Salud/disponibilidad no incrementan contadores de actividad ni los logs de negocio. Los contadores se reinician al reemplazar una réplica; `rate` y etiquetas por pod permiten interpretarlos.

CPU/RAM continuas corresponden a los servicios indicados, no al total de Windows ni al proceso PostgreSQL/Spark. La capacidad de Windows/Docker se mide separadamente. Spark permanece detenido en el modo normal; no se afirma instrumentación de sus Workers en esta etapa.

## Retención y conservación completa

Prometheus: retención temporal 24 h y tamaño de bloques 128 MB, WAL con segmentos de 16 MB. La retención de tamaño no es una cuota dura sobre WAL/head, volúmenes o todo el disco. Los respaldos fechados se conservan sin eliminación automática.

Volúmenes activos `inudi-cuota-prometheus` y `inudi-cuota-grafana`, 512/128 MiB y subdirectorio `data/`; los anteriores se conservan. Para exportar, el script detiene primero los tres servicios; un contenedor auxiliar sin red archiva **todos** los archivos de TSDB/WAL y Grafana/SQLite, con manifiesto de tamaño, SHA-256, propietario y modo. No se copia una base activa a ciegas. El auxiliar queda detenido y conservado.

Cada `datos/respaldos/monitoreo/<fecha>/` contiene `monitoreo.tar.gz`, `archivos.json` y logs; `ultimo.json` identifica la copia. Gzip conserva los bytes completos, incluidos archivos binarios grandes, sin omitir WAL o SQLite. Se utilizan archivos comprimidos para conservar también segmentos preasignados sin superar límites de archivo de GitHub. No se agregan exclusiones ni `.gitignore`.

Al iniciar en un entorno sin ambos volúmenes, se restaura el último archivo automáticamente antes de arrancar. Si falta solo uno, se detiene el inicio para evitar sobrescribir el otro. Restauración manual en nombres nuevos:

```powershell
python -B scripts/monitoreo_local.py restaurar --directorio datos/respaldos/monitoreo/20261207T171229868148Z --prometheus inudi-prom-otra-copia --grafana inudi-graf-otra-copia
```

Ese comando exige destinos inexistentes, verifica el SHA del archivo, valida rutas y comprueba cada archivo restaurado. No sustituye el principal. Cambiar los nombres de los volúmenes y puertos de un perfil propio antes de arrancar la copia.

## Verificaciones realizadas

[Resultado y consultas](../evidencias/monitoreo/verificacion-actual.json): 60 lecturas HTTP, incluidos doce 404 esperados, sin nuevos alumnos/matrículas ni cambios en cinco tablas/cuatro secuencias. Se comprobaron seis objetivos saludables, CPU/RAM y base por réplica, contadores, p95 y plantillas sin IDs. La consulta desde el backend Grafana devolvió dos series; hay diez paneles aprovisionados. Una sonda a una ruta inexistente devolvió `probe_success 0`, verificando que no es una constante de éxito.

Respaldo probado: `20261207T171229868148Z`, SHA-256 `a6a56552088f747aef1bb2ffa7b65f3c78a0e3eff95b33fb6d1030ecf927b9b3`, cuatro archivos completos comprimidos en 247 022 bytes. Se restauró en volúmenes independientes: SHA por archivo igual, consulta histórica `up` en el mismo instante idéntica y dashboard recuperado idéntico. La copia atendió en 9091/3011, se exportó nuevamente y quedó detenida; el principal se reanudó. Archivos en [ensayo de recuperación](../datos/recuperacion/monitoreo/20261207T171155116394Z/restauracion.env).

[Tres muestras de recursos](../evidencias/monitoreo/recursos.json) con la pila normal: seguimiento aproximadamente 212.59–214.26 MiB; total de contenedores 901.33–902.38 MiB; Windows libre 1041.62–1058.50 MiB. El nodo incluye los pods: no se suman dos veces. Son muestras posteriores a las consultas, no prueba de capacidad máxima ni consumo total de WSL/Windows. Límites conjuntos de nodo, proxy, PostgreSQL y seguimiento: 3616 MiB, inferiores a los 3.74 GiB visibles en Docker; no equivalen a reservas.

## Incidencias corregidas

- El primer arranque de Grafana alcanzó 100 PIDs al iniciar fuentes empaquetadas que el panel no usa. Se conservaron logs y se deshabilitaron esas fuentes, manteniendo Prometheus y paneles necesarios; muestras finales: 15 PIDs de Grafana.
- Descubrimiento de pods correcto pero scrape 403: faltaba capturar por separado namespace/nombre al construir la ruta del proxy. Se añadió la expresión `(.*);(.*)`, sin ampliar RBAC.
- Grafana respondía dentro de Docker pero su red solo interna no publicaba 3010 en este motor. Se añadió su red de entrada; el puerto quedó restringido a loopback.
- La consulta GitHub de publicaciones recibió 403 por límite de API; se verificaron etiquetas/digests en Docker Hub y fuentes oficiales sin desactivar TLS. Se conserva el material consultado en `tmp/monitoreo/`.
- Se corrigió la codificación de acentos del plan que había quedado alterada durante la edición anterior. No se modifica material original del curso.

## Alcance y siguiente trabajo

R07 comprobado dentro de esta PC. El [paso 8](PRUEBAS_CARGA_Y_RECUPERACION.md) comprobó después carga, escalado y fallo con criterios previos y métricas. Las 60 consultas solo validan instrumentación; no son una prueba de capacidad. No hay alertas, escalado automático ni continuidad ante pérdida física de la PC implementados por este paso. La diferencia frente al despliegue cloud original sigue declarada en la [matriz](REQUISITOS_Y_RUBRICA.md).

Referencias: [configuración de Prometheus](https://prometheus.io/docs/prometheus/latest/configuration/configuration/), [almacenamiento](https://prometheus.io/docs/prometheus/latest/storage/), [configuración Grafana](https://grafana.com/docs/grafana/latest/setup-grafana/configure-grafana/), [respaldo Grafana](https://grafana.com/docs/grafana/latest/administration/back-up-grafana/) y [acceso de lectura/versiones](https://grafana.com/docs/grafana/latest/setup-grafana/configure-access/configure-authentication/anonymous-auth/).

La [parada/reanudación integrada](../evidencias/local/etapa-07-cierre-reinicio.txt) terminó correctamente. La [revisión visual](../evidencias/monitoreo/revision-visual.json) quedó pendiente: navegador integrado no disponible y control nativo detenido al no poder determinar con certeza la URL de Chrome. No se realizaron acciones UI posteriores ni se afirma contar con capturas del panel.

En el ensayo del paso 8 se pausó únicamente Grafana para disponer de memoria; Prometheus/Blackbox continuaron y Grafana se reanudó después. Su scrape inactivo durante la pausa es intencional. Hay capturas reales Docker y gráficos de mediciones; la inspección visual se completó posteriormente con autorización para Playwright; [capturas reales](../evidencias/capturas/README.md).

## Revisión previa al informe

Se corrigieron las referencias de color de disponibilidad (0 rojo/1 verde), réplicas (0 rojo/1 amarillo/2 verde) y p95 (0.8/1 s), y se etiquetó la ausencia de muestras. CPU identifica porcentaje de un núcleo; esto no añade alertas ni cambia la política de escalado. El archivo aprovisionado coincide con la API y las diez consultas respondieron sin error; la geometría declarada no se solapa. Renderizado y capturas reales fueron comprobados posteriormente; [evidencias](../evidencias/capturas/README.md). [Resultados](../evidencias/revision-previa/revision.json) y [revisión completa](REVISION_PREVIA_AL_INFORME.md).

El archivo íntegro de cierre se verificó por SHA y contiene el panel actualizado en el almacenamiento unificado `resource.spec` de SQLite. La tabla heredada `dashboard` está vacía en esta instalación; no se interpreta ese hecho como pérdida de paneles. La copia de SQLite revisada procede del archivo consistente con servicios detenidos, sin copiar archivos vivos. [Cierre y respaldos](../evidencias/revision-previa/cierre.json).

## Actualización de cuotas y capturas

Las menciones anteriores a capturas pendientes describen el estado histórico. Ahora están [capturadas y revisadas](../evidencias/capturas/README.md). Se usan [discos de capacidad fija y cuotas de red](CUOTAS_DISCO_Y_RED.md), con exportación de logs/artefactos y respaldo de imágenes consistente integrado en el sincronizador. Mantener operación por turnos; no ejecutar directamente Compose sin preparar los dispositivos.

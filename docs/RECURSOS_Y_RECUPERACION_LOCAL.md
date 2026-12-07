# Paso 4: recursos y recuperación en esta PC

Verificado el 2026-12-07, America/Lima. El sistema principal queda iniciado en <http://127.0.0.1:8010/>. Se conservó su volumen y no se modificaron sus alumnos, matrículas ni secuencias durante el ensayo.

Actualización posterior del paso 5: el modo activo es [Kubernetes local](KUBERNETES_LOCAL.md), con el mismo PostgreSQL. Para repetir este ensayo del paso 4, detener Kubernetes y volver primero a Compose con los comandos de ese documento. Las mediciones y los 28 registros citados aquí corresponden al ensayo histórico del paso 4; el estado posterior se documenta por separado.

## Recursos de la PC

Fuente: [inventario y cinco muestras](../evidencias/local/etapa-04-recursos.json), recogidas con `scripts/revisar_recursos.ps1`. Son observaciones sin generador de carga; la actividad habitual de Windows puede influir. No sustituyen las pruebas de carga del paso 8.

| Elemento | Resultado observado |
| --- | --- |
| Procesador | Intel Core i5-10400, 6 núcleos, 12 procesadores lógicos. |
| Memoria física/visible de Windows | 7.83 GiB. |
| Memoria libre de Windows en cinco muestras | 535.70–550.90 MiB. Es una medición puntual, no una reserva garantizada. |
| Docker Desktop/WSL2 | 12 procesadores lógicos, 3.74 GiB visibles para Linux; Engine 29.8.0, cgroup v2, almacenamiento overlayfs. |
| Linux dentro del runtime | `MemAvailable` observado: 2,988,100 KiB, aproximadamente 2.85 GiB. No es memoria adicional a la RAM física. |
| Disco C: | 12.35 GiB libres. Se midió el disco del sistema; no se verificó la ubicación física del VHDX de Docker. |
| Disco D:, donde está el repositorio | 183.04 GiB libres. |
| Disco E: | 22.98 GiB libres. |

| Servicio | RAM mostrada por `docker stats` | CPU mostrada por Docker | Límite configurado e inspeccionado |
| --- | --- | --- | --- |
| API e interfaz | 43.87–44.10 MiB | 0.12–13.01 % | 0.5 CPU, 256 MiB y 100 PIDs. |
| PostgreSQL | 19.76–20.31 MiB | 0.00–0.01 % | 1 CPU, 512 MiB y 100 PIDs. |

La CPU porcentual usa la convención de Docker; no se presenta como porcentaje del total de los 12 hilos de Windows. Los máximos de ambas memorias no necesariamente ocurrieron a la vez. Las cuotas suman 768 MiB, pero eso no representa el consumo total de Docker/WSL o Windows.

En el cgroup de la API se leyó `memory.max=268435456`, `cpu.max=50000 100000` y `pids.max=100`. `memory.current` incluía aproximadamente 65.45 MiB; su contabilidad incluye memoria que `docker stats` puede descontar, por eso no se sustituye una medida por la otra.

**Conclusión operativa:** el prototipo actual y la recuperación secuencial funcionan. La memoria libre de Windows está ajustada; todavía no se ha demostrado que Kubernetes, Spark Master + 2 Workers y monitoreo quepan simultáneamente. Antes de levantar esos componentes se repetirá la medición y se probarán cuotas y tamaño del laboratorio. No se cambia la configuración global de WSL, no se cierran aplicaciones ajenas ni se añade otro equipo.

Como criterio de planificación, se propone dejar al menos 1 GiB de margen visible en Linux y buscar mayor holgura en Windows antes de ensayos nuevos. No es un requisito del docente ni capacidad ya reservada. Las futuras fases se prepararán por separado; la demostración integrada seguirá pendiente hasta ejecutarse y medirse.

## Red y límites efectivos

La [prueba real de conectividad](../evidencias/local/etapa-04-recuperacion.json) comprobó:

- La API resuelve `postgres` mediante DNS de Docker y conecta a 5432 por la red `inudi-local_datos`.
- PostgreSQL pertenece solo a `datos`, marcada `internal: true`, y no publica 5432 en el host.
- La API pertenece a `entrada` y `datos`, y publica únicamente `127.0.0.1:8010`.
- Una sonda conectada **solo a entrada** no resuelve `postgres` y tampoco puede conectar directamente a la IP privada de PostgreSQL en 5432. La sonda detenida se conserva como `inudi-red-20261207152817046159`; sus resultados están versionados.

Los nombres de servicio son los destinos configurados; las IP dinámicas inspeccionadas solo se usaron para la prueba negativa. Son redes locales Docker, sin VPC ni subred cloud contratada. El host y quien administra Docker conservan privilegios sobre los contenedores; el aislamiento probado corresponde al cliente de la red de entrada.

Estado histórico del paso 4: CPU/RAM/PIDs tenían cuotas observadas y faltaban límites de disco/red. Ahora se implementaron [capacidad ext4 y velocidad TBF verificadas](CUOTAS_DISCO_Y_RED.md). No se configuró cuota de IOPS. En aquella medición, `io.max` de la API estaba vacío y no se configuró control de tasa de red. Se registra esa ausencia; no se afirma haber demostrado incompatibilidad del runtime. Esa brecha de capacidad/tasa fue abordada en la actualización de cuotas. El espacio libre del disco es capacidad disponible, no una cuota impuesta a PostgreSQL.

Referencias de implementación: [recursos de contenedores](https://docs.docker.com/engine/containers/resource_constraints/), [redes Compose](https://docs.docker.com/reference/compose-file/networks/) y [volúmenes Compose](https://docs.docker.com/reference/compose-file/volumes/).

## Recuperación local independiente

Resultado: [ensayo aprobado](../evidencias/local/etapa-04-recuperacion.json). El tiempo observado desde iniciar la creación del PostgreSQL nuevo hasta tener la API de la copia saludable fue **23.405 segundos**. Excluye preparación/backup previo, validaciones posteriores y reanudación del principal; no es un RTO empresarial garantizado.

1. Se comprobó que API y PostgreSQL principales estaban iniciados y que el puerto 8011 estaba libre.
2. Se pausó la API principal para impedir escrituras durante la comparación. Se generó un SQL lógico consistente y se verificó SHA-256.
3. Se guardó un snapshot de las cuatro tablas y tres secuencias y se pausó PostgreSQL principal.
4. Se crearon contenedores, redes y un volumen **nuevos**, sin montar `inudi-local-postgres`: proyecto `inudi-recuperacion-20261207152817046159`, volumen `inudi-recuperacion-20261207152817046159-postgres`.
5. Se restauró el SQL en una transacción en el PostgreSQL nuevo. Coincidieron las filas completas de 3 cursos, 28 alumnos, 28 matrículas y un registro de migración; también las secuencias y el checksum de la migración frente al SQL del repositorio.
6. Se construyó/inició la API de la copia desde el código y las referencias declaradas. Respondieron la pantalla HTML, `/ready` y el catálogo en localhost:8011 mientras el entorno principal estaba pausado.
7. Solo en la copia se crearon un alumno y una matrícula ficticios adicionales y se comprobaron ambos duplicados HTTP 409. La copia terminó con 29 alumnos y 29 matrículas; esos registros no pasaron al principal.
8. Se exportó la copia con `pg_dump` a un SQL versionado, incluidos los datos adicionales. Se detuvieron sus servicios, conservando contenedores, redes, volumen, configuración, snapshots y logs.
9. Se reanudaron los servicios principales. Se comprobaron el volumen original, igualdad de todas las tablas/secuencias y `/ready` saludable en 8010.

Se usó Docker ya instalado y las imágenes/caché disponibles; no se reinstalaron Windows ni Docker y no se simuló la pérdida del disco físico. Es recuperación **manual** en otra instancia local de PostgreSQL. Posteriormente, el paso 5 comprobó la sustitución automática de un pod; el escenario integrado con Workers, carga y monitoreo del paso 8 sigue pendiente.

Archivos conservados del ensayo:

- [Resultado](../datos/recuperacion/20261207152817046159/resultado.json), [snapshot original](../datos/recuperacion/20261207152817046159/snapshot-origen.json), [snapshot restaurado](../datos/recuperacion/20261207152817046159/snapshot-restaurado.json) y [snapshot final de la copia](../datos/recuperacion/20261207152817046159/snapshot-copia-final.json).
- [Datos nuevos solo de la copia](../datos/recuperacion/20261207152817046159/datos-prueba-copia.json), [SQL de la copia](../datos/recuperacion/20261207152817046159/respaldo-recuperado.sql), [configuración ficticia](../datos/recuperacion/20261207152817046159/recuperacion.env) y [comandos/salidas](../datos/recuperacion/20261207152817046159/comandos.jsonl).
- SQL de origen: `datos/respaldos/inudi-20261207T152832262467Z.sql`, SHA-256 `20f136cae021435451697cb643e6554794cc03229cd61bb254650446575907f9`. SQL final de la copia: SHA-256 `b2f579f5f09b2923911d000284f9ea9531cffc6f14b1a85cd21c0b9bbc2db9bd`.

## Perfiles y comandos reproducibles

Estos son modos de operación documentados; no se presentan como claves `profiles:` de Compose.

| Modo | Servicios activos | Persistencia/cierre |
| --- | --- | --- |
| Trabajo normal | API y PostgreSQL principales, puerto 8010; cuotas conjuntas 768 MiB. | `iniciar-local.ps1`; al cerrar, `detener-local.ps1` respalda antes de detener. |
| Ensayo de recuperación | Principal pausado; copia temporal en 8011 con las mismas cuotas. | El verificador exporta la copia, la detiene y reanuda el principal. Cada ejecución usa un volumen distinto. |
| Reposo | Servicios detenidos. | SQL, logs, contenedores y volúmenes conservados; no se ejecutan borrados, `down -v` ni `prune`. |
| Kubernetes posterior del paso 5 | Perfil ya implementado; ver su documento. | Spark/monitoreo y viabilidad integrada siguen pendientes, con pruebas por etapas en esta PC. |

Desde la raíz del repositorio, con el sistema principal iniciado:

```powershell
.\scripts\revisar_recursos.ps1
python -B scripts/verificar_recuperacion_local.py
# Otra ejecución puede usar un puerto libre diferente:
python -B scripts/verificar_recuperacion_local.py --puerto 8012
```

El segundo comando pausa brevemente el sistema principal durante el ensayo; cada ejecución conserva una copia nueva, un alumno/matrícula ficticios solo en ella y su respaldo. No hace falta repetirlo para trabajar normalmente. Si falla, se registra el resultado y se intenta reanudar el principal; los archivos ya generados permanecen disponibles para revisar. Los comandos exactos y nombres de cada ejecución se guardan en su `comandos.jsonl`.

El cierre habitual sigue siendo `scripts/sincronizar.ps1`: actualiza el respaldo **principal** y sube todos los archivos. La copia de ensayo tiene su propio SQL dentro de `datos/recuperacion/`; no sustituye `datos/respaldos/ultimo.json`.

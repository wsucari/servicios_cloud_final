# Cuotas de disco y red

Configuración ejecutada en esta PC. [Parámetros](../config/cuotas/local.json), [controlador](../infraestructura/cuotas/agente.py) y [operación](../scripts/cuotas_local.py). No se modificó WSL ni se contrataron recursos externos.

## Almacenamiento

| Datos | Capacidad nominal | Dispositivo reservado |
| --- | ---: | --- |
| PostgreSQL | 512 MiB | loop300 |
| Prometheus, incluidos WAL y bloques | 512 MiB | loop301 |
| Grafana | 128 MiB | loop302 |
| Logs compartidos de API | 64 MiB | loop303 |
| Spark: entradas, salidas, eventos y scratch compartidos | 1024 MiB | loop304 |
| Comprobación aislada de llenado | 8 MiB | loop305 |

Son imágenes ext4 de tamaño fijo dentro del volumen `inudi-cuotas-imagenes`. El espacio útil es menor por metadatos/journal; no se promete la capacidad nominal completa para archivos. Son discos, no tmpfs: no reservan 2.2 GiB de RAM. El espacio físico se consume al escribir. Se conservan los volúmenes originales de PostgreSQL y monitoreo; su migración se hizo con los servicios detenidos, sin cambiar tablas ni SQL aplicados. [Registro de migración](../evidencias/cuotas/migracion-volumenes.json).

Los servicios Compose montan exclusivamente `data/` mediante `volume.subpath`. El nodo monta el disco API en `/var/inudi/cuotas/api`; un initContainer comprueba su dispositivo y marcador antes de iniciar cada réplica. No basta crear una carpeta con el mismo nombre. Los reinicios de nodo/PostgreSQL pasan por los scripts para preparar primero esos dispositivos; no se habilitó su arranque automático sin esta comprobación.

La API solicita 16 MiB y limita 48 MiB de almacenamiento efímero por pod. El namespace admite solicitudes/límites de 64/192 MiB. Esto complementa el disco de logs compartido: Kubernetes no contabiliza ese hostPath como almacenamiento efímero. La raíz de los servicios de aplicación es de solo lectura; los temporales Compose tienen tmpfs explícitos pequeños y consumen la RAM del contenedor al usarse. Las imágenes/cachés del motor, metadatos del nodo, logs administrativos del runtime y el propio repositorio quedan fuera de estas cuotas de datos. No se configuró un límite de IOPS.

[Prueba de llenado](../evidencias/cuotas/prueba-disco.json): el disco independiente de 8 MiB devolvió `ENOSPC` al llenarse. Se conservaron los 3 145 728 bytes escritos. No se llenaron PostgreSQL ni los discos de trabajo. El primer verificador suponía erróneamente más de 4 MiB útiles en un ext4 tan pequeño; se corrigió ese supuesto y se conserva su fallo en las trazas, sin cambiar el tamaño ni el criterio de rechazo por falta de espacio.

## Red

| Servicio | Mb/s de entrada y de salida, por interfaz |
| --- | ---: |
| Cada pod API y API Compose | 5 |
| PostgreSQL | 10 |
| Prometheus y Grafana | 5 |
| Blackbox | 1 |
| Cada proceso Spark de Compose | 20 |
| Historial Spark | 5 |

Se usa `tc` con TBF, ráfaga de 32 KiB y cola de 400 ms. El ingreso se redirige a IFB. Las anotaciones CNI están presentes; además cada pod aplica el límite antes de iniciar mediante un initContainer con `NET_ADMIN`. Esa capacidad termina con el initContainer: la API normal sigue sin privilegios y con raíz de solo lectura.

El controlador Compose vigila solo los nombres del proyecto y vuelve a aplicar el límite cuando cambia el contenedor o su inicio. Su intervalo es de tres segundos: puede existir ese breve intervalo antes de aplicar una cuota a un nuevo contenedor Compose. En contenedores con varias interfaces el límite es por interfaz, no una suma global. No es una cuota de transferencia mensual ni limita el adaptador de Windows.

[Protocolo previo](../evidencias/cuotas/protocolo-red.json) y [verificación](../evidencias/cuotas/verificacion.json): 8 MiB de ceros verificados por sentido sobre un pod API real. Ingreso 4 787 128 bit/s en 14.019 s; egreso 4 787 881 bit/s en 14.016 s. Ambos dentro del margen previamente fijado de 2.5–6 Mb/s. El resultado TCP útil incluye el efecto de las cabeceras y no debe presentarse como una garantía para cualquier carga. Las qdisc y sus contadores quedaron registrados; no se modificaron datos de negocio. La política temporal del puerto 9001 se retiró al concluir y el pod cliente completado se conserva.

El controlador auxiliar usa privilegios y el namespace PID del motor dentro de Docker para preparar loop y configurar `tc`. No expone puertos ni tiene red; consulta únicamente GET en su implementación de la API Docker. El socket montado como solo lectura no impone por sí mismo permisos de lectura a esa API. Es administración local de este proyecto, no un patrón de seguridad para un servicio público.

## Uso, respaldo y recuperación

```powershell
python -B scripts/kubernetes_local.py iniciar
python -B scripts/cuotas_local.py estado
python -B scripts/verificar_cuotas.py
python -B scripts/procesar_analitica.py
./scripts/sincronizar.ps1 -SoloPreparar
```

No iniciar directamente los Compose en un entorno sin preparar discos. `cuotas_local.py preparar` crea o restaura las imágenes y valida dispositivos reservados; aborta si alguno está ocupado por otro archivo. No reutiliza un dispositivo ajeno ni reinicializa un volumen existente.

Antes de sincronizar se exportan SQL, logs del disco API, estado Kubernetes y el archivo completo de monitoreo. Después se pausan las escrituras, se desmontan los discos y se guarda cada imagen comprimida con SHA-256 del original y del gzip en `datos/respaldos/cuotas/`. El archivo `ultimo.json` permite restaurarlas en un motor sin esas imágenes; el SQL sigue disponible como respaldo lógico independiente. Si un disco continúa montado el respaldo falla, sin copiar a ciegas una base activa. Los servicios que estaban activos se reanudan al terminar. Spark debe estar detenido para este archivo completo.

Las ejecuciones nuevas de Spark se preparan en el repositorio, se copian al disco de 1 GiB y exportan de vuelta con entradas, salidas, eventos y temporales. [Prueba sobre fuentes conservadas](../evidencias/cuotas/spark-con-cuotas.json). Esa prueba no publica otro reporte ni atribuye sus resultados a nuevas operaciones. La operación normal y Spark se ejecutan por turnos por el margen de memoria de esta PC.

La ejecución `20261207T212257750543Z` terminó con código 0, referencias iguales y tareas en ambos ejecutores. Se conserva el intento previo que falló al cargar JNI: Docker añadió `noexec` por defecto al tmpfs y se corrigió mediante `exec` explícito, sin aumentar sus 16 MiB. El segundo cálculo fue correcto; su verificador se detuvo por un error histórico de Grafana (PID 0 durante parada), ajeno a los cuatro procesos Spark. La [auditoría posterior](../evidencias/cuotas/spark-auditoria-20261207T212257750543Z.json) comprueba sus inicios exactos, raíces de solo lectura, volumen acotado y TBF a 20 Mb/s, conservando el resultado previo como fallido. El controlador ahora omite procesos detenidos/PID 0 y distingue errores activos de históricos. También se corrigió la lectura del verificador de UTF-8 en Windows; los datos originales no se alteraron.

Para comprobar un respaldo sin sustituir los discos principales:

```powershell
python -B scripts/restaurar_discos_copia.py
```

Ese comando usa el mismo restaurador de imágenes que el arranque, conserva una copia independiente, verifica ambos SHA-256 y ejecuta `e2fsck -fn` y montaje de solo lectura. [Resultado de restauración](../evidencias/cuotas/restauracion-discos.json). No se monta esa copia en los servicios principales.

## Referencias técnicas

- [Docker: volúmenes y subdirectorios](https://docs.docker.com/engine/storage/volumes/).
- [Kubernetes: almacenamiento efímero y exclusión de hostPath](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#local-ephemeral-storage).
- [CNI: TBF, ingreso/egreso e IFB](https://www.cni.dev/plugins/current/meta/bandwidth/).

Estos límites implementan la configuración elegida para R03 en el entorno disponible. No demuestran despliegue cloud, tolerancia a la pérdida de esta PC ni capacidad empresarial.

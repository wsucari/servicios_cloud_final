# Levantar el sistema desde un clon

Este repositorio conserva código, datos simulados, SQL, métricas, paneles, seis discos de datos y las referencias/recetas de las diez imágenes Docker necesarias. Las capas de contenedores se descargan o construyen; no se suben a Git, por aclaración expresa del usuario. Cada clon se ejecuta como un sistema independiente en una sola PC. No se distribuye el clúster entre equipos ni se necesita una cuenta cloud.

## Requisitos del equipo

- Windows x64 con Python 3.11 o posterior de 64 bits y Git.
- Docker Desktop iniciado, con contenedores Linux/amd64 y backend WSL2. El arranque comprueba el motor y no instala ni cambia su configuración global.
- Versiones comprobadas en esta PC: Docker Engine 29.8.0, Compose 5.5.1 y cgroup v2. Otra versión debe admitir `volume.subpath`, volúmenes ext4 sobre loop y los permisos del controlador; si no, actualizar el entorno antes de prometer el mismo comportamiento.
- Al menos 3.5 GiB visibles en Docker para Kubernetes; esta PC tiene 7.83 GiB físicos y ejecuta Spark por turnos. El modo Compose alternativo comprueba un mínimo de 1.5 GiB en Docker.
- Espacio para el clon y los datos Docker: las imágenes descargadas y construidas suman varios GiB y los discos restaurados tienen 2.20 GiB nominales. Reservar al menos 20 GiB libres entre las ubicaciones de Git y Docker para la recuperación y sus temporales. Los recursos del equipo condicionan el rendimiento.
- Internet para clonar, descargar las ocho imágenes públicas fijadas por digest, construir API/cuotas desde sus Dockerfile y obtener componentes internos K3s. Las dependencias Python y la base de la API están fijadas; la herramienta de cuotas también instala iproute2 desde los repositorios Debian. Las imágenes propias pueden tener otro ID tras reconstruirse; no se promete identidad binaria ni un primer arranque sin red.

No hace falta instalar PostgreSQL, Spark, Grafana, FastAPI ni sus dependencias en Windows. k3d para Windows está incluido y su SHA-256 se comprueba. Otros sistemas operativos o ARM requieren una adaptación; no se presentan como probados.

## Clonar y verificar

```powershell
git clone https://github.com/wsucari/servicios_cloud_final.git
cd servicios_cloud_final
python --version
docker info
python -B scripts/preparar_clon.py verificar
```

La verificación comprueba el manifiesto ligero de imágenes y los contextos de construcción, además de las huellas del SQL, seis discos comprimidos, archivo completo de monitoreo y binario k3d. Si falta un archivo o cambia una huella, se detiene. No omitir carpetas ni descargar solo los PDF.

## Arranque principal

```powershell
python -B scripts/preparar_clon.py iniciar
```

El comando descarga las ocho imágenes públicas que falten, fijadas por digest, y valida sus identificadores. Construye API y cuotas desde el código del clon, usando la caché de capas disponible sin depender de que las imágenes propias ya existan. Después prepara las cuotas, restaura los discos que no existan, inicia PostgreSQL, aplica migraciones y crea/inicia K3s con dos réplicas de la API. Recupera Prometheus/Grafana y genera otra credencial de lectura en memoria. Las dependencias de la aplicación se instalan dentro de Docker; Windows solo necesita los requisitos indicados.

El primer inicio de Grafana puede tardar varios minutos: se espera hasta 300 s. Prometheus usa segmentos de bloques de 16 MiB para poder compactar dentro de su disco nominal de 512 MiB; no es necesario ampliar ese disco ni borrar el historial para resolver la preasignación predeterminada.

Enlaces:

- Sistema: <http://127.0.0.1:8010/>.
- Grafana: <http://127.0.0.1:3010/d/inudi-servicios/inudi?kiosk>.
- Prometheus: <http://127.0.0.1:9090/>.

Las credenciales ficticias de desarrollo están en `config/local.env` y `config/monitoreo/local.env`. PostgreSQL no publica un puerto al host. No cambiar esas credenciales por datos reales y subirlos a Git.

Para comprobar el arranque:

```powershell
python -B scripts/kubernetes_local.py estado
Invoke-RestMethod http://127.0.0.1:8010/ready
```

## Qué se recupera

| Contenido | Ubicación versionada | Recuperación |
| --- | --- | --- |
| Diez imágenes Docker | `datos/imagenes-docker/manifest.json` y Dockerfile/fuentes | Ocho públicas descargadas por digest; API y cuotas construidas desde código. Las capas completas son la única excepción autorizada a la subida. |
| Datos de negocio | `datos/respaldos/ultimo.json` y SQL | Respaldo lógico; restauración automática si PostgreSQL está vacío. |
| Seis discos | `datos/respaldos/cuotas/ultimo.json` | Se reconstruyen cuando faltan, con SHA del gzip y del original. Se conservan discos existentes. |
| TSDB/WAL y Grafana SQLite | `datos/respaldos/monitoreo/ultimo.json` | Discos restaurados o archivo completo en volúmenes vacíos; no se copian archivos activos. |
| Entradas/resultados Spark y temporales | `datos/analitica/`, `tmp/spark/` y disco Spark | Archivos originales y resultados conservados. |
| Código, configuración y herramientas | `sistema/`, `infraestructura/`, `config/`, `scripts/`, `herramientas/` | Incluidos completos en Git. |

Las imágenes de contenedor son distintas de las imágenes ext4 de datos: se necesitan ambos conjuntos. Los contenedores, IP internas, pods, marcas horarias y token Kubernetes se regeneran; no se copian a ciegas sus identidades del equipo anterior. Los registros de negocio deben conservarse, mientras los nuevos valores de CPU, RAM y latencia dependerán de la PC.

Prometheus conserva una retención activa de 24 h. Al iniciar tiempo después, pueden desaparecer muestras antiguas de la vista activa; sus archivos históricos completos siguen en los respaldos versionados. Para consultar un corte conservado debe seleccionarse su intervalo o restaurarse su archivo en una copia independiente. No se interpretan los indicadores actuales como una reproducción de mediciones anteriores.

## Imágenes Docker y reconstrucción

```powershell
python -B scripts/imagenes_docker.py verificar
python -B scripts/imagenes_docker.py preparar
```

`verificar` comprueba las referencias y contextos del repositorio. `preparar` descarga las imágenes públicas que falten y construye API/cuotas en ese orden. El arranque principal ya incluye este paso. Si cambian las fuentes, Docker reconstruye las capas afectadas; no hace falta exportar tar ni subir imágenes pesadas.

Para volver a consultar todos los registros y reconstruir sin caché:

```powershell
python -B scripts/imagenes_docker.py preparar --reconstruir --descargar
```

Ese comando no elimina las imágenes anteriores ni sus volúmenes. Las fuentes, Dockerfile, restricciones de paquetes y configuraciones están en Git. Los datos de PostgreSQL/Grafana/Prometheus/Spark están en los respaldos versionados, independientemente de las imágenes de sus programas.

## Spark y modo alternativo

Spark se opera por turnos, sin ejecutarlo junto con la aplicación y monitoreo en esta PC:

```powershell
python -B scripts/procesar_analitica.py
```

Ese comando genera un nuevo corte analítico y lo publica; no es necesario ejecutarlo para consultar el reporte ya restaurado. Conserva los archivos generados y reanuda el modo de aplicación anterior.

Si se necesita el modo Compose alternativo, detener primero Kubernetes:

```powershell
python -B scripts/kubernetes_local.py detener
python -B scripts/preparar_clon.py iniciar --modo compose
```

Compose no reproduce la orquestación ni inicia el monitoreo Kubernetes. No ejecutar ambas API simultáneamente en 8010. Para volver al modo principal, detener Compose con el cierre general y ejecutar el arranque principal.

## Cerrar y guardar el trabajo

```powershell
powershell -ExecutionPolicy Bypass -File scripts/detener-local.ps1
powershell -ExecutionPolicy Bypass -File scripts/sincronizar.ps1 -Mensaje 'Guardar el avance completo'
```

La política solo se aplica al proceso invocado; no modifica la configuración global de PowerShell. El sincronizador respalda PostgreSQL, exporta los servicios y discos de forma consistente, valida el manifiesto Docker sin exportar sus capas, fuerza la inclusión completa y comprueba que el commit exista en el remoto. Mantener Docker iniciado hasta completar la copia.

## Problemas que requieren detenerse

- Si Docker no responde, iniciar Docker Desktop y esperar a su motor Linux antes de repetir.
- Si 8010, 3010, 9090 o 6550 están ocupados, identificar el propietario antes de cambiar puertos. No cerrar aplicaciones ajenas automáticamente.
- Los loops 300 a 305 están reservados al proyecto. Si pertenecen a otro origen, el control aborta; no sobrescribirlos.
- Otro clon en la misma PC comparte los nombres del motor. El controlador rechaza una carpeta diferente de la que usa actualmente. Un clon no crea por sí solo un entorno aislado; usar el checkout original o un motor independiente, sin borrar sus volúmenes para forzar el arranque.
- Un disco o volumen con datos existentes se conserva. No ejecutar `down -v`, `prune`, reinicializaciones ni restauración destructiva para resolver un error de inicio.

## Verificación conservada

La [prueba del paquete vigente](../evidencias/portabilidad/clon-descargable.json) clonó solo `main` mediante transporte Git, sin hardlinks ni ramas con capas archivadas. Desde ese clon se verificaron los respaldos, se prepararon las imágenes y se recuperó el último SQL en contenedores/volúmenes independientes: 3 cursos, 36 alumnos, 36 matrículas, 3 migraciones y 1 reporte, con cuatro secuencias idénticas, ocho rutas HTTP correctas y 20 archivos de monitoreo restaurados con SHA coincidentes. Las copias de prueba se detuvieron y sus archivos nuevos se conservaron en este repositorio.

El flujo vigente de descarga/construcción pasó: ocho referencias públicas consultadas, API/cuotas construidas sin caché y [arranque completo verificado](../evidencias/portabilidad/arranque-descargable-verificado.json), con datos y cuatro secuencias intactos, Grafana sano y seis objetivos activos. Las capas públicas que ya existían no se borraron; se verificó su manifiesto en el registro.

Antes de la aclaración sobre el peso se probó una carga de imágenes archivadas; esa ruta fue reemplazada por descarga/construcción y no forma parte del paquete publicado. El comando principal arrancó API/Kubernetes y monitoreo, con seis objetivos saludables y datos/secuencias intactos. [Verificación del arranque](../evidencias/portabilidad/arranque-verificado.json).

Se creó un clon local del commit `e5474888ce3478ac5efdf8d5b43f9f80c717c213` en otra carpeta, sin hardlinks, antes de la aclaración sobre imágenes descargables. Los datos y procedimientos de recuperación no cambian con esa aclaración. Desde él se verificaron los archivos y se restauraron cinco tablas/cuatro secuencias, una API en 8012 con ocho rutas correctas, 21 archivos de monitoreo y seis discos en destinos independientes. Los 3 cursos, 36 alumnos, 36 matrículas, 3 migraciones y 1 reporte coinciden. Las pruebas se detuvieron y sus SQL/logs/evidencias se incorporaron al repositorio; los volúmenes de prueba se conservan. También se comprobó el rechazo de un controlador ligado a otro checkout.

[Resultado del clon](../evidencias/portabilidad/verificacion-clon.json), [SQL/API y métricas](../evidencias/portabilidad/inudi-validacion-clon-20261208t154307981870z/resultado.json), [discos](../evidencias/portabilidad/discos-desde-clon.json). Esto no equivale a instalar Windows/Docker desde cero ni a probar otra PC física.

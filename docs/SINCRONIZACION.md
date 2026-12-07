# Versionado completo y recuperación en esta PC

## Principio

Todo el trabajo necesario debe estar en este repositorio: PDF, documentación, código, configuración portable, datos, respaldos, evidencias, binarios y temporales. No se utiliza ni se debe crear `.gitignore`, tampoco vacío o con solo comentarios. No se usan patrones de exclusión.

Git comparte archivos y su historial. No instala programas ni transporta automáticamente el estado interno de Docker, de un servidor cloud o de una base de datos.

El alcance vigente del 2026-12-07 establece ejecución totalmente local en esta única PC. Se mantiene GitHub para conservar archivos e historial; subir el repositorio no despliega el sistema ni sus servicios en la nube.

## Recrear una copia local cuando sea necesario

El repositorio actual ya está preparado. Si se necesita recuperar una copia, elegir otra carpeta de esta misma PC y clonar; no hace falta hacerlo para cada sesión:

```powershell
git clone https://github.com/wsucari/servicios_cloud_final.git
cd servicios_cloud_final
git status --branch --short
```

Instalar Git, Docker Desktop con motor Linux y Python 3.11 o posterior para los scripts. Disponer de autenticación con permiso de escritura para subir cambios. La API y PostgreSQL se construyen/ejecutan en contenedores; no se necesita instalar el servidor PostgreSQL ni las dependencias FastAPI en Windows.

Después de clonar e iniciar Docker Desktop:

```powershell
.\scripts\iniciar-local.ps1
```

Primero se preparan los discos acotados y se restauran sus imágenes desde `datos/respaldos/cuotas/ultimo.json` si faltan. Si el disco PostgreSQL aún está vacío, el arranque restaura el SQL versionado; si contiene datos, los conserva. Luego se aplican migraciones pendientes antes de actualizar la API, sin reinicializar datos. Las pantallas quedan en `http://127.0.0.1:8010/`; el contrato técnico se conserva en [API](API_LOCAL.md), sin Swagger/OpenAPI público.

Las imágenes y programas son parte del entorno instalado y se reconstruyen/descargan desde referencias y dependencias fijadas. Los datos del proyecto se conservan mediante SQL consistentes y logs versionados; no se depende de copiar a ciegas archivos activos del volumen Docker. Otra carpeta de trabajo en esta PC puede compartir el mismo volumen Compose: clonar por sí solo no crea un entorno aislado. Las pruebas de recreación deberán preparar un entorno independiente y conservar intacto el volumen actual.

## Antes de comenzar una sesión

```powershell
git status --short
git pull --ff-only
```

Si hay trabajo local sin guardar o historias divergentes, conservarlo y resolver la situación antes de continuar. No usar `reset --hard`, `clean`, sobrescrituras ni subidas forzadas para hacer coincidir el repositorio local con el remoto.

## Al terminar una sesión

Desde el paso 5, si Kubernetes está activo, `sincronizar.ps1` exporta también recursos/eventos del namespace y el respaldo principal mediante `kubernetes_local.py exportar`. Se incluyen los logs persistidos por pod, manifiestos, configuración generada, evidencias y k3d Windows versionado. El clúster usa el mismo PostgreSQL principal; no hay un segundo respaldo de negocio que deba fusionarse.

1. Actualizar bitácora, decisiones y documentos afectados.
2. Mantener Docker Desktop iniciado; el script de sincronización generará el respaldo consistente de PostgreSQL en `datos/respaldos/`.
3. Conservar también temporales y archivos locales necesarios dentro de la raíz.
4. Ejecutar el script desde la raíz:

```powershell
.\scripts\sincronizar.ps1 -Mensaje 'Documenta el avance realizado'
```

Cuando existe `datos/respaldos/ultimo.json`, el script actualiza primero el respaldo. Si PostgreSQL estaba detenido, lo inicia temporalmente y luego lo vuelve a detener. Después incluye todo con `git add -f -A -- .`, comprueba cobertura, crea commit si hay cambios, sube la rama actual a `origin` y compara hashes. Si el respaldo falla, no sube. No borra archivos ni resuelve conflictos automáticamente.

Para preparar y revisar sin crear commit ni subir:

```powershell
.\scripts\sincronizar.ps1 -SoloPreparar
git diff --cached --stat
```

Para verificar después de incluir los archivos:

```powershell
.\scripts\verificar-versionado.ps1
```

Si Windows impide ejecutar un script local por su política de ejecución, se puede invocar solo ese proceso sin cambiar la política global:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\sincronizar.ps1 -Mensaje 'Documenta el avance realizado'
```

## Alternativa con comandos Git

```powershell
python -B scripts/base_datos.py respaldar
git add -f -A -- .
.\scripts\verificar-versionado.ps1
git diff --cached --stat
git commit -m 'Documenta el avance realizado'
git push origin main
```

Usar `main` mientras sea la rama elegida. Si no hay cambios nuevos, no hace falta crear otro commit. Una subida rechazada debe resolverse sin descartar el trabajo local.

### Sesiones exclusivas de documentación con Docker apagado

La regla permanente permite documentar que no se modificaron datos y qué respaldo se validó. Si la sesión solo cambia documentación y no accede ni escribe en PostgreSQL, puede conservarse el último SQL versionado, verificando su SHA-256 y registrando archivo/fecha en la bitácora. No se presenta como un respaldo recién exportado ni como comprobación del estado actual de un volumen apagado.

En ese caso se puede usar `git add -f -A -- .`, la auditoría, commit y push manuales, con comprobación del hash remoto. El script habitual sigue exigiendo respaldo activo y no se modifica para omitirlo silenciosamente. Si hubo cambios en datos o no puede justificarse su ausencia, corresponde iniciar el entorno y exportar antes de declarar completa la sincronización de datos.

## Base de datos: respaldo y restauración implementados

`scripts/base_datos.py` usa `pg_dump` para generar una exportación lógica consistente. Guarda todos los SQL con timestamp y registra el último archivo, tamaño, motor y SHA-256 en `datos/respaldos/ultimo.json`. El script de sincronización ejecuta esta exportación antes de preparar el commit.

```powershell
python -B scripts/base_datos.py respaldar
python -B scripts/base_datos.py restaurar --destino inudi_recuperacion
```

La segunda instrucción crea otra base; no reemplaza los datos actuales de la aplicación. El nombre destino debe comenzar con `inudi_`. Si ya existe, la operación se detiene salvo que se indique `--reemplazar`.

Para sustituir expresamente el contenido de la base local de la aplicación con el último respaldo:

```powershell
python -B scripts/base_datos.py restaurar --destino inudi_matriculas --reemplazar
```

Se verifica SHA-256 antes de restaurar y se aplica el SQL en una transacción. No se elimina la base completa; si falla la carga de objetos/datos, la transacción revierte. El arranque utiliza este procedimiento automáticamente solo cuando no existe el volumen local.

Se probó exportación, restauración en otra base de esta PC, igualdad de datos, cierre y reinicio. La etapa 2 añade cursos, alumnos, matrículas, migración y secuencias. El paso 4 también verificó [recreación con contenedores, redes y volumen independientes](RECURSOS_Y_RECUPERACION_LOCAL.md), conservando el principal. Se usó Docker ya instalado; no se reinstaló el runtime ni se probó fallo físico. Las evidencias previas y las del nuevo ensayo se conservan en `evidencias/local/`.

Cada ensayo del paso 4 guarda además `datos/recuperacion/<ejecucion>/`: configuración ficticia, comandos, snapshots, logs y `respaldo-recuperado.sql`. Ese SQL incluye los registros creados solo en la copia y también se sube a Git. El volumen de la copia queda conservado y detenido; no reemplaza al respaldo principal identificado por `datos/respaldos/ultimo.json`.

Los logs están en `datos/logs/api.jsonl` mediante bind mount y también se versionan. Las sondas operativas periódicas no se registran como actividad académica para el dataset.

Copiar o subir únicamente código, `.env` o YAML no mueve las filas de una base de datos. Un volumen Docker tampoco viaja solo al ejecutar `git push`.

## Carpetas vacías y archivos grandes

Git no conserva carpetas vacías. Usar `.gitkeep` o un README para que aparezcan al clonar.

Si un archivo supera los límites del alojamiento, conservarlo y resolver su transporte con un mecanismo versionado como Git LFS. No añadirlo a una exclusión ni dejarlo únicamente en una máquina.

La metadata interna `.git` no se sube como contenido del proyecto: el clon la reconstruye mediante el protocolo Git.

Desde el paso 7 el sincronizador también exporta TSDB/WAL y Grafana/SQLite completos mediante `monitoreo_local.py exportar`, con servicios detenidos y reanudación posterior. Versiona archivos comprimidos y manifiestos, sin ignorar archivos grandes ni depender solo de volúmenes. El respaldo y su restauración independiente están [comprobados](MONITOREO_LOCAL.md).

El sincronizador también detiene escrituras, desmonta los discos acotados y comprime sus imágenes completas con SHA-256; después reanuda los servicios previamente activos. No debe ejecutarse con Spark/historial activos. [Cuotas y recuperación](CUOTAS_DISCO_Y_RED.md).

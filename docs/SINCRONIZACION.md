# Sincronización entre PC y laptop

## Principio

Todo el trabajo necesario debe estar en este repositorio: PDF, documentación, código, configuración portable, datos, respaldos, evidencias, binarios y temporales. No se utiliza ni se debe crear `.gitignore`, tampoco vacío o con solo comentarios. No se usan patrones de exclusión.

Git comparte archivos y su historial. No instala programas ni transporta automáticamente el estado interno de Docker, de un servidor cloud o de una base de datos.

El alcance vigente del 2026-12-07 establece ejecución totalmente local. Se mantiene GitHub para sincronizar los archivos de ambos equipos; subir el repositorio no despliega el sistema ni sus servicios en la nube.

## Primera vez en otro equipo

Elegir una carpeta de trabajo y clonar:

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

Si no existe el volumen `inudi-local-postgres`, el arranque restaura el último SQL versionado. Si el volumen ya existe, se conservan sus datos. Luego se aplican migraciones pendientes antes de actualizar la API; esto permite incorporar alumnos/matrículas sin perder cursos anteriores. La aplicación queda en `http://127.0.0.1:8010/docs` (documentación de la API; interfaz de usuario pendiente).

Las imágenes y programas son parte del entorno instalado y se reconstruyen/descargan desde referencias y dependencias fijadas. Los datos del proyecto viajan mediante SQL consistentes y logs versionados; no se depende de copiar a ciegas archivos activos del volumen Docker.

## Antes de comenzar una sesión

```powershell
git status --short
git pull --ff-only
```

Si hay trabajo local sin guardar o historias divergentes, conservarlo y resolver la situación antes de continuar. No usar `reset --hard`, `clean`, sobrescrituras ni subidas forzadas para hacer coincidir los equipos.

Trabajar preferentemente en un equipo por vez y subir el cierre de sesión antes de pasar al otro.

## Al terminar una sesión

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

Se verifica SHA-256 antes de restaurar y se aplica el SQL en una transacción. No se elimina la base completa; si falla la carga de objetos/datos, la transacción revierte. El arranque utiliza este procedimiento automáticamente solo cuando el equipo todavía no tiene el volumen.

Se probó exportación, restauración en otra base local, igualdad de datos, cierre y reinicio. La etapa 2 añade verificación de cursos, alumnos, matrículas, registro de migraciones y secuencias de IDs. La laptop aún está pendiente. Las evidencias están en `evidencias/local/etapa-01.json`, `evidencias/local/etapa-02.json` y `tmp/prueba-cierre-reinicio-etapa-01.txt`.

Los logs están en `datos/logs/api.jsonl` mediante bind mount y también se versionan. Las sondas operativas periódicas no se registran como actividad académica para el dataset.

Copiar o subir únicamente código, `.env` o YAML no mueve las filas de una base de datos. Un volumen Docker tampoco viaja solo al ejecutar `git push`.

## Carpetas vacías y archivos grandes

Git no conserva carpetas vacías. Usar `.gitkeep` o un README para que aparezcan al clonar.

Si un archivo supera los límites del alojamiento, conservarlo y resolver su transporte con un mecanismo versionado como Git LFS. No añadirlo a una exclusión ni dejarlo únicamente en una máquina.

La metadata interna `.git` no se sube como contenido del proyecto: el clon la reconstruye mediante el protocolo Git.

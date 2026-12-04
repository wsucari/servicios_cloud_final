# Sincronización entre PC y laptop

## Principio

Todo el trabajo necesario debe estar en este repositorio: PDF, documentación, código, configuración portable, datos, respaldos, evidencias, binarios y temporales. No se utiliza ni se debe crear `.gitignore`, tampoco vacío o con solo comentarios. No se usan patrones de exclusión.

Git comparte archivos y su historial. No instala programas ni transporta automáticamente el estado interno de Docker, de un servidor cloud o de una base de datos.

## Primera vez en otro equipo

Elegir una carpeta de trabajo y clonar:

```powershell
git clone https://github.com/wsucari/servicios_cloud_final.git
cd servicios_cloud_final
git status --branch --short
```

Instalar Git y disponer de autenticación con permiso de escritura para subir cambios. Los scripts usan PowerShell. Las herramientas de la futura aplicación se documentarán al implementarla; todavía no existe un comando para arrancarla.

## Antes de comenzar una sesión

```powershell
git status --short
git pull --ff-only
```

Si hay trabajo local sin guardar o historias divergentes, conservarlo y resolver la situación antes de continuar. No usar `reset --hard`, `clean`, sobrescrituras ni subidas forzadas para hacer coincidir los equipos.

Trabajar preferentemente en un equipo por vez y subir el cierre de sesión antes de pasar al otro.

## Al terminar una sesión

1. Actualizar bitácora, decisiones y documentos afectados.
2. Cuando exista base de datos y cambien sus datos, generar su respaldo consistente en `datos/respaldos/`.
3. Conservar también temporales y archivos locales necesarios dentro de la raíz.
4. Ejecutar el script desde la raíz:

```powershell
.\scripts\sincronizar.ps1 -Mensaje 'Documenta el avance realizado'
```

El script incluye todo con `git add -f -A -- .`, comprueba la cobertura, crea un commit si hay cambios, sube la rama actual a `origin` y compara el commit local con el de esa rama en el remoto. Se detiene si encuentra errores; no borra archivos ni resuelve conflictos automáticamente.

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
git add -f -A -- .
.\scripts\verificar-versionado.ps1
git diff --cached --stat
git commit -m 'Documenta el avance realizado'
git push origin main
```

Usar `main` mientras sea la rama elegida. Si no hay cambios nuevos, no hace falta crear otro commit. Una subida rechazada debe resolverse sin descartar el trabajo local.

## Base de datos: condición obligatoria cuando se implemente

El respaldo de la futura base de datos es una tarea pendiente de la etapa de aplicación. El script actual sincroniza archivos; **todavía no ejecuta un volcado ni una restauración**.

Cuando exista persistencia:

- PostgreSQL: preparar exportación lógica consistente y restauración reproducible.
- Si se elige SQLite u otro motor: preparar una copia consistente según el motor, no copiar archivos abiertos a ciegas.
- Guardar respaldos, migraciones, semillas y scripts dentro del repositorio.
- Registrar qué versión del sistema, esquema y dataset corresponde al respaldo.
- Verificar que se restaura en otro entorno y que las matrículas y resultados coinciden.
- Integrar el respaldo en el cierre de sesión antes de declarar completa una sincronización con datos modificados.

Copiar o subir únicamente código, `.env` o YAML no mueve las filas de una base de datos. Un volumen Docker tampoco viaja solo al ejecutar `git push`.

## Carpetas vacías y archivos grandes

Git no conserva carpetas vacías. Usar `.gitkeep` o un README para que aparezcan al clonar.

Si un archivo supera los límites del alojamiento, conservarlo y resolver su transporte con un mecanismo versionado como Git LFS. No añadirlo a una exclusión ni dejarlo únicamente en una máquina.

La metadata interna `.git` no se sube como contenido del proyecto: el clon la reconstruye mediante el protocolo Git.

# Bitácora del proyecto

Registrar cada sesión que cambie archivos, configuración, infraestructura, datos o evidencias. Usar fechas de `America/Lima` y describir resultados reales.

## 2026-12-04 - Revisión del curso y preparación del repositorio

### Solicitud

Preparar la raíz para conservar y sincronizar todo el proyecto entre la PC y la laptop, incluidos PDF, temporales, datos, archivos locales y futuras anotaciones. Crear primero la documentación para entender el trabajo y alojar después aquí el sistema.

### Hallazgos

- Se revisaron los 24 PDF de `material-avanzado-durante-el-curso/`, incluidas diapositivas como imágenes.
- `Proyecto_Final.pdf` del material es idéntico a `Proyecto_Final_Indicaciones.pdf` de la raíz.
- Las semanas 17 y 18 contienen marcadores de contenido en elaboración.
- La carpeta recibida tiene PDF, sin los repositorios o scripts de las prácticas mencionadas.
- Git ya estaba inicializado en la raíz, en `main`, con commit `d2dad6f` y remoto `https://github.com/wsucari/servicios_cloud_final.git`.
- Los 25 PDF existentes ya estaban versionados. No se reemplazó el repositorio ni su historial.

### Trabajo preparado

- README general, especificaciones, matriz de requisitos, arquitectura, plan e índice del informe.
- Registro de configuración, decisiones y esta bitácora.
- Instrucciones permanentes en `AGENTS.md` para registrar futuros avances y conservar todos los archivos.
- Política de Git sin patrones de exclusión, atributos para texto/binarios y marcadores de carpetas vacías.
- Directorios para futuro sistema, infraestructura, configuración, datasets, respaldos, evidencias y entregables.
- Scripts para auditar cobertura de archivos y preparar/subir sesiones completas.

### Estado y verificación

- Se comprobó que `main` y `origin/main` coincidían antes de editar.
- Se verificaron los enlaces locales de los 19 documentos Markdown: sin enlaces rotos.
- Se comprobó que `.gitignore` no contiene patrones y que ningún PDF original fue modificado.
- Se comprobó la sintaxis de los scripts y su preparación mediante Windows PowerShell: la auditoría detectó archivos todavía no incluidos y pasó después de agregarlos.
- Se reforzó la lectura UTF-8 de nombres en el índice para admitir rutas con tildes entre equipos. El archivo temporal de comprobación se conserva en `tmp/`.
- Se ejecutó la sincronización completa desde Windows PowerShell: 60 archivos locales y 60 incluidos en Git, sin archivos omitidos, por aproximadamente 72.03 MiB.
- Se creó y subió el commit inicial de documentación `5641913` a `origin/main`; el script comprobó que el hash remoto coincidía con el local.
- Se conserva el temporal de comprobación con tilde y los marcadores de todas las carpetas vacías necesarias. No se limpiaron archivos en esta etapa.
- El cierre registra estas verificaciones en la bitácora y marca terminada la etapa 0 del plan; la herramienta vuelve a comprobar el remoto al publicar este registro.
- Todavía no existen aplicación, base de datos, clúster ni despliegue.
- La exportación y restauración de datos se implementarán junto con la primera funcionalidad persistente; no se presentan como terminadas.

### Próximo trabajo

Cerrar el alcance del prototipo, revisar capacidad de ambos equipos y comprobar la cuenta/créditos de nube antes de dimensionar y construir el sistema.

## 2026-12-04 - Corrección de la política de Git

- El usuario aclaró que no quiere un archivo `.gitignore`, aunque no excluya contenido.
- Se eliminó el archivo y se actualizaron README, instrucciones permanentes, sincronización y decisión D011.
- Se conserva el registro histórico de su creación inicial; la regla vigente es no crearlo.
- El cierre de esta corrección utiliza la auditoría de todos los archivos y la comparación del commit local con el remoto mediante el script de sincronización.

## 2026-12-04 - Etapa 1 local: tecnología, API y catálogo

### Objetivo y decisiones

El usuario pidió comenzar el sistema local paso a paso, registrar avances y precisar los lineamientos tecnológicos. Se documentó que la guía no fija lenguaje/framework web y se eligió Python/FastAPI con PostgreSQL. La interfaz posterior será HTML/CSS/JavaScript. Ver [Tecnología y lineamientos](TECNOLOGIA_Y_LINEAMIENTOS.md) y decisiones D012 a D016.

### Entorno comprobado

- PC: aproximadamente 7.8 GiB RAM, Intel Core i5-10400 y 12 procesadores lógicos. Laptop pendiente de revisar.
- Python host 3.11.9; Docker Engine 29.8.0; Compose 5.5.1. Docker Desktop estaba apagado y se inició.
- El puerto 8000 ya estaba ocupado; se eligió 8010 sin detener el otro proceso.
- API en contenedor: Python 3.11.18, FastAPI 0.165.1, Uvicorn 0.55.0 y psycopg 3.3.9. PostgreSQL 16.16. Bases de imagen fijadas por digest y dependencias resueltas conservadas.

### Implementación

- `sistema/api/`: API 0.1.0 con inicio, `/health`, `/ready`, OpenAPI y `GET /api/v1/cursos`.
- `infraestructura/local/`: Compose de API/PostgreSQL, healthchecks, redes separadas, CPU/RAM y SQL de catálogo ficticio.
- `config/local.env`: parámetros y credenciales ficticias de desarrollo, versionados.
- Logs escritos directamente en `datos/logs/api.jsonl`; las sondas periódicas se separan de la actividad académica.
- `scripts/base_datos.py`: exportación lógica, manifest SHA-256 y restauración transaccional. No se elimina la base completa al reemplazar objetos/datos.
- `iniciar-local.ps1`: conserva un volumen existente; en un equipo sin volumen restaura el último respaldo antes de iniciar API.
- `detener-local.ps1`: respalda y detiene sin borrar datos; `sincronizar.ps1`: actualiza respaldo antes de incluir/subir archivos.

### Incidencia y solución

La telemetría nativa de FastAPI 0.165.1 produjo HTTP 500 por una firma incompatible de `get_logger` con OpenTelemetry API 1.46.0. Se conservó la salida y se desactivó esa telemetría mediante el parámetro `telemetry`, manteniendo activos los logs propios. La API quedó saludable después de reconstruir su imagen. No se presenta esto como una implementación de Prometheus/Grafana.

### Verificaciones realizadas

- Sintaxis Python, sintaxis PowerShell y validación de Compose.
- Enlaces locales de documentación revisados y ausencia de `.gitignore` comprobada.
- HTTP 200 en salud, conexión con PostgreSQL, catálogo, OpenAPI y documentación `/docs`.
- Catálogo de tres cursos ficticios, códigos esperados y caracteres UTF-8 correctos.
- Exportación SQL y restauración en otra base del mismo servidor local; datos originales y restaurados iguales.
- Restauración transaccional sobre esa copia existente, conservando intacta la base original.
- Cierre, respaldo con PostgreSQL detenido, reinicio y catálogo conservado.
- Prueba real de clon/arranque/restauración en la laptop: pendiente.

### Evidencias y datos

- [Pruebas de etapa 1](../evidencias/local/etapa-01.json).
- [Entorno](../evidencias/local/entorno.json) y [referencias de imágenes](../evidencias/local/imagenes-base.json).
- [Recursos efectivos de contenedores](../evidencias/local/recursos-contenedores.json).
- [Incidencia de telemetría](../evidencias/local/incidencia-fastapi-telemetria.txt).
- [Inicio local](../tmp/inicio-local-etapa-01.txt) y [cierre/reinicio](../tmp/prueba-cierre-reinicio-etapa-01.txt), conservados como temporales.
- Respaldos SQL consecutivos y manifest en `datos/respaldos/`; datos de negocio actuales: solo tres cursos de prueba.

### Alcance y siguiente paso

Esta etapa implementa la base local, no el sistema completo de matrículas ni los módulos cloud del proyecto final. Siguen pendientes alumnos, registro/consulta de matrículas, duplicados, interfaz, Spark, Kubernetes, monitoreo, escalado, nube e informe final. El próximo paso funcional es alumnos y matrículas.

Al cerrar la sesión se ejecuta sincronización completa: respaldo, inclusión forzada de archivos, auditoría y comparación del commit con `origin/main`. No se crea `.gitignore` y no se limpian temporales.

## 2026-12-04 - Etapa 2 local: alumnos y matrículas sin duplicados

### Solicitud

Continuar con alumnos y registro de matrículas, evitar duplicados, anotar todo y subir todos los archivos a Git sin `.gitignore`.

### Implementación y decisiones

- API actualizada a `0.2.0`, con módulos de conexión, contratos, alumnos y matrículas separados.
- Alta de alumnos con nombres/apellidos recortados, espacios normalizados y correo validado con `EmailStr`/email-validator 2.4.0. Correo recortado, en minúsculas y único en PostgreSQL. dnspython 2.9.2 fijado como dependencia; no se envían correos.
- Consultas de alumnos por ID y búsqueda de nombre/correo, con listas paginadas.
- Registro transaccional de matrícula: existencia/actividad de alumno y curso, claves foráneas y `UNIQUE(alumno_id, curso_id)`.
- Consulta de matrícula por ID y filtros por alumno, curso, estado y fechas UTC. Estado actual: `ACTIVA`; anulaciones/cohortes no implementadas.
- Respuestas: 201 al crear, 409 por duplicados/inactividad, 404 por referencias ausentes, 422 por entrada inválida y 503 ante indisponibilidad de PostgreSQL.
- Migración `002_alumnos_matriculas.sql` aplicada sobre el volumen existente. Respaldo previo: [SQL antes de migrar](../datos/respaldos/inudi-20261204T210045018706Z.sql).
- Runner de migraciones con registro SHA-256, bloqueo asesor y transacción; repetición idempotente sin reinicializar datos. Arranque local integrado: restauración si procede, migración y actualización de API.
- Catálogo anterior conservado sin cambios; imagen actual `inudi-matriculas-api:0.2.0`.
- Decisiones D017 a D020 y [contrato de API](API_LOCAL.md) actualizados junto con especificaciones, configuración, arquitectura, plan e índice del informe.

### Verificación real

- 34 casos aprobados mediante `python -B scripts/verificar_matriculas.py` contra la API/PostgreSQL locales.
- Altas y consultas, normalización de nombres/correo y texto UTF-8.
- Rechazo secuencial de correo duplicado y matrícula duplicada.
- Ocho altas simultáneas del mismo correo: una respuesta 201 y siete 409; una sola fila persistida.
- Ocho matrículas simultáneas del mismo alumno/curso: una 201 y siete 409; una sola fila persistida.
- Rechazo de duplicados por escritura SQL directa con SQLSTATE 23505 en ambas restricciones únicas.
- Un alumno puede matricularse en otro curso y varios alumnos pueden usar el mismo curso.
- Rechazos por correo/nombre inválidos, campos extra, referencias ausentes e IDs negativos, booleanos, strings o fuera de bigint.
- Búsqueda, filtros, paginación, rango de fechas invertido y fecha máxima sin desbordamiento.
- Alumno ficticio marcado inactivo para probar rechazo de matrícula; ese dato se conserva como fixture.
- Migración repetida: ninguna reaplicación ni reinicialización.
- Exportación y restauración a otra base local: cursos, alumnos, matrículas, registro de migraciones y secuencias iguales a la fuente.
- Las pruebas en la laptop siguen pendientes; esto no se presenta como un ensayo físico en otro equipo.
- Sintaxis Python/PowerShell, Compose y enlaces locales revisados; las 19 dependencias instaladas coinciden con el lock. Ausencia de `.gitignore` y hash del respaldo comprobados. Los PDF originales permanecen sin cambios.

### Archivos, datos y evidencias

- [Última evidencia de etapa 2](../evidencias/local/etapa-02.json); se conserva además el JSON histórico con identificador de ejecución.
- Solicitudes ficticias: `datos/datasets/pruebas-matriculas-<ejecucion>.json`.
- [Versiones de dependencias](../evidencias/local/dependencias-0.2.0.txt) y [referencia de imagen](../evidencias/local/imagenes-api-0.2.0.json).
- [Primer arranque/migración](../tmp/inicio-local-etapa-02.txt), [arranque de validación](../tmp/inicio-local-etapa-02-validacion.txt) y [salida de pruebas](../tmp/pruebas-matriculas-etapa-02.txt).
- Se conservan tres alumnos y tres matrículas ficticios creados por esta ejecución, incluidos sus estados e IDs; no se realizó limpieza posterior.
- Se mantienen logs JSONL y todos los SQL de respaldo, tanto anteriores como posteriores a la migración y las pruebas.

### Cierre y pendientes

La sincronización de cierre actualiza el respaldo, incluye todos los archivos, audita cobertura y comprueba el hash remoto. Se conserva el historial de Git y no se crea `.gitignore`.

La API queda disponible en `http://127.0.0.1:8010/docs`. Próximo paso funcional: interfaz web. Autenticación, Spark, Kubernetes, monitoreo, nube, informe y prueba real en laptop siguen pendientes.

## 2026-12-04 - Verificación y sincronización solicitada

- El usuario pidió comprobar y subir los últimos cambios.
- Se confirmó que el commit funcional `e9127c2` ya coincidía con `origin/main`; no había archivos pendientes al iniciar esta comprobación.
- Se ejecuta nuevamente el cierre completo: respaldo PostgreSQL actualizado, inclusión de todos los archivos, auditoría y verificación del hash remoto.
- Esta sesión no modifica funcionalidades ni introduce `.gitignore`; conserva el historial y todos los respaldos anteriores.

## 2026-12-07 - Ejecución completamente local y nuevo plan

### Instrucción y alcance vigente

- El usuario indicó que no se desplegará en nube y que todo se hará localmente; pidió una nueva anotación, estado y plan completo.
- Se registra D021: API, interfaz, PostgreSQL, Kubernetes, Spark y monitoreo se ejecutarán en los equipos locales. No se crearán cuentas/créditos ni se contratará hosting.
- Se mantiene GitHub para sincronizar archivos entre PC y laptop, según el acuerdo previo; no es un despliegue del sistema.
- Se conserva el requisito híbrido/cloud de la guía original y se documenta la adaptación, sin atribuir al docente una aceptación no comprobada.
- La comparación física/cloud se mantiene como cálculo teórico para el informe, sin aprovisionar recursos.

### Estado revisado

- Pasos 0 a 2 terminados: preparación/Git, API/catálogo y alumnos/matrículas sin duplicados.
- Se revisó la evidencia del 2026-12-04: 34 casos aprobados, concurrencia y restauración. No se ejecutaron nuevamente esas pruebas en esta sesión.
- El siguiente trabajo es el paso 3, interfaz web. Siguen pendientes capacidad/portabilidad real en laptop, Kubernetes local, Spark/reportes, métricas, escala/fallos y entregables.
- Docker Desktop está apagado en esta revisión; no se afirma que la API esté actualmente en línea.

### Documentación modificada

- Plan completo reorganizado en pasos 0 a 10 con tareas, dependencias, criterios de cierre y estado real.
- Plan anterior conservado íntegro en [Histórico 2026-12-04](historico/PLAN_DE_TRABAJO_2026-12-04.md).
- Actualizados README, instrucciones permanentes, decisiones, especificaciones, arquitectura, configuración, matriz de requisitos, índice del informe y notas de sincronización.
- Se retiraron del plan vigente las tareas de elegir proveedor, validar créditos y aprovisionar nube; D008 queda reemplazada por D021.
- Se registra la medición pendiente de laptop y la falta de comprobación de que toda la pila quepa simultáneamente en la PC de 7.8 GiB. Repartir servicios por LAN es una opción a evaluar, no una implementación existente.

### Datos y verificación

- Sesión exclusiva de documentación: no se modificó código de aplicación, esquema, datasets ni datos de PostgreSQL.
- Se validó el SHA-256 del respaldo existente [SQL del 2026-12-04](../datos/respaldos/inudi-20261204T215700103764Z.sql), identificado por `datos/respaldos/ultimo.json`: `46b1bc802de87b9f479b0f9b0f23d0d01d53044bcaa007ce129bcc68b869ac1b`.
- No se generó un nuevo respaldo ni se afirma haber inspeccionado el contenido actual de un volumen Docker apagado.
- Las verificaciones de cierre de esta documentación son enlaces/coherencia, ausencia de `.gitignore`, cobertura de archivos y comparación del commit local con el remoto al sincronizar. No se añaden pruebas que repitan la documentación.
- Se conservan PDF, temporales, datos, respaldos e historial previos; no se realiza limpieza.

## 2026-12-07 - Aclaración: todo en esta única PC

- El usuario aclaró que solo dispone de esta PC y que todo se realizará aquí. Se registra D024; reemplaza la alternativa de varios equipos de D023 y las referencias anteriores a trabajo entre PC y laptop.
- Corregidos AGENTS, README, plan, arquitectura, especificaciones, configuración, matriz de requisitos, índice, lineamientos y documentación de versionado/recuperación. Las tareas vigentes ya no dependen de otra máquina.
- GitHub se conserva para versionar todos los archivos. El sistema y sus servicios se ejecutarán en esta misma PC; no se autoriza despliegue externo.
- Se medirá el consumo y se ajustarán cuotas/perfiles dentro de esta máquina. La referencia anterior es de aproximadamente 7.8 GiB RAM; la viabilidad de toda la pila simultánea sigue pendiente de comprobación.
- Las pruebas de fallo previstas serán de procesos, réplicas o Workers locales; no se presentarán como continuidad ante la pérdida física de la PC.
- El avance no cambia: pasos 0 a 2 terminados; siguiente paso 3, interfaz web. No se implementó otra funcionalidad en esta sesión.
- Se corrigió únicamente el texto informativo `limite` de `scripts/verificar_local.py`, para que las futuras evidencias describan el alcance real de una sola PC. No cambió la lógica ni se ejecutaron pruebas funcionales.
- Se conservan la bitácora, decisiones y evidencias anteriores como historial; sus menciones a otro equipo no representan el plan vigente.
- No se inició Docker ni se accedió o modificó PostgreSQL, esquemas o datasets. Se validó el respaldo existente `datos/respaldos/inudi-20261204T215700103764Z.sql`, de 2026-12-04 UTC: SHA-256 `46b1bc802de87b9f479b0f9b0f23d0d01d53044bcaa007ce129bcc68b869ac1b`, 8387 bytes, ambos coinciden con `ultimo.json`. No es una nueva exportación ni una inspección del volumen actual.
- Verificados enlaces locales de Markdown, ausencia de `.gitignore` y sintaxis del verificador sin ejecutarlo. Resultado conservado en [revisión de PC única](../evidencias/local/revision-pc-unica-2026-12-07.txt).
- Cierre: inclusión forzada de todos los archivos, auditoría `scripts/verificar-versionado.ps1`, revisión del diff, commit y subida a `origin/main`; la coincidencia de hashes local/remoto se comprueba después de subir.

## 2026-12-07 - Etapa 3: pantallas locales de cursos, alumnos y matrículas

### Implementación

- Solicitud del usuario: continuar con las pantallas en esta PC, registrar el avance y subir todos los archivos sin `.gitignore`.
- Se inició Docker Desktop y se conservó el volumen PostgreSQL existente. No se reinicializó el catálogo ni se modificaron migraciones aplicadas.
- Interfaz HTML/CSS/JavaScript creada dentro de `sistema/api/app/static/`, con diseño adaptable y recursos locales. FastAPI sirve `/` y `/assets/` en el puerto 8010; no se añaden servicios ni dependencias. API/imagen actualizada a 0.3.0; resumen JSON anterior de `/` disponible en `/api/v1`.
- Cursos: catálogo real, búsqueda y acción para matricular con curso preseleccionado. Alumnos: formulario, búsqueda, paginación, estado y acciones de matrícula/consulta. Matrículas: búsqueda/selección paginada de alumno, curso, alta, listado y filtros por curso, alumno y fechas.
- Se muestran errores de validación, conflictos de correo/matrícula, carga, listas vacías e indisponibilidad. Envíos bloqueados mientras esperan respuesta, sin reintentos automáticos de escritura. La unicidad sigue protegida en PostgreSQL.
- Fechas visibles en America/Lima y filtros diarios UTC expresamente etiquetados. Páginas de 20, sin inventar totales. Decisiones D025 y D026 registradas.

### Verificación real y datos conservados

- [24 comprobaciones de navegador](../evidencias/local/etapa-03-navegador.json): flujo completo de alumno/matrícula, correo repetido en mayúsculas, matrícula repetida, búsqueda, filtros, vacío, recarga, paginación, selector, teclado y ancho 390 × 844. Capturas y procedimiento en [Pantallas locales](INTERFAZ_LOCAL.md).
- [34 casos HTTP/SQL aprobados](../evidencias/local/etapa-02-20261207151209426840.json), ejecutados nuevamente contra API 0.3.0: concurrencia, restricciones SQL, filtros, migración idempotente y restauración. Se conserva la evidencia anterior fechada; `etapa-02.json` señala la última ejecución.
- Se conservaron 25 alumnos y 25 matrículas nuevos: uno de cada uno desde navegador, tres de cada uno de la regresión y 21 de cada uno para paginación. El total verificado quedó en 3 cursos, 28 alumnos, 28 matrículas y un registro de migración. No se borraron datos de prueba.
- `scripts/preparar_datos_interfaz.py` conserva los 21 alumnos/matrículas de paginación y exporta SQL; dataset en `datos/datasets/interfaz-paginacion-20261207151216966164.json`.
- [HTTP y restauración](../evidencias/local/etapa-03-http-restauracion.json): seis rutas/recursos con HTTP 200; restauración en `inudi_interfaz_20261207151256190543`, igualdad de las cuatro tablas y secuencias de cursos, alumnos y matrículas. Se validó el SQL `inudi-20261207T151255985857Z.sql`, SHA-256 `f0d50c5adca79aed13a0439db5f86a991aba6389b26fda62b3c8a05d60b9a3dc`. Los respaldos adicionales de inicio/pruebas/cierre también se conservan; `ultimo.json` identifica el más reciente.
- PostgreSQL se detuvo y reinició manualmente para comprobar aviso y `Reintentar`; quedó iniciado. Esto no es recuperación automática ni completa R09/paso 8. Las restauraciones son en bases independientes del mismo servidor en esta PC, sin sobrescribir la base de trabajo; no demuestran reconstrucción completa ni tolerancia al fallo físico.
- Incidencias corregidas y verificadas: adorno del banner solapado en ancho estrecho e indicador de conexión desactualizado tras reintentar. Se conserva la captura inicial. No se observaron errores JavaScript; los errores HTTP 409/503 registrados corresponden a pruebas deliberadas.

### Documentación y cierre

- Actualizados README, plan, decisiones, configuración, arquitectura, especificaciones, matriz, índice, lineamientos y notas de recuperación. Nuevo manual `docs/INTERFAZ_LOCAL.md` con uso, capturas, límites y comandos.
- Pasos 0 a 3 terminados. Siguiente: paso 4, recursos/red/recuperación local, antes de integrar Kubernetes, Spark y monitoreo. Reportes, escalado y pruebas automáticas de resiliencia siguen pendientes.
- Comandos principales: `scripts/iniciar-local.ps1`, `python -B scripts/verificar_matriculas.py`, `python -B scripts/preparar_datos_interfaz.py`, `python -B scripts/verificar_interfaz.py`, `node --check sistema/api/app/static/app.js`; salidas conservadas en `evidencias/local/` y `tmp/`.
- [Revisión final](../evidencias/local/etapa-03-revision-final.txt): 104 enlaces locales válidos, sintaxis Python/JavaScript, resultados de pruebas y ausencia de `.gitignore` comprobados.
- Cierre mediante respaldo consistente actualizado, `git add -f -A -- .`, auditoría `scripts/verificar-versionado.ps1`, revisión de enlaces/diff, commit, push y comprobación de hash remoto. Se incluyen código, datos, SQL, logs, capturas y temporales; no se crea `.gitignore` ni se limpia contenido.

## 2026-12-07 - Paso 4: recursos de esta PC y recuperación local

### Recursos y red

- Solicitud del usuario: revisar recursos, verificar recuperación local, registrar y subir todo sin `.gitignore`.
- Nuevo `scripts/revisar_recursos.ps1`: inventario y cinco muestras conservadas en [recursos](../evidencias/local/etapa-04-recursos.json) e histórico fechado. PC con i5-10400 de 6 núcleos/12 hilos, 7.83 GiB RAM física y Docker/WSL2 con 3.74 GiB visibles. Windows libre: 535.70–550.90 MiB en las muestras.
- Espacio libre observado: C: 12.35 GiB, D: 183.04 GiB y E: 22.98 GiB. No se limpió ningún disco, imagen, volumen, temporal o respaldo; tampoco se modificó WSL ni se cerraron aplicaciones ajenas.
- API: 43.87–44.10 MiB y 0.12–13.01 % de CPU reportados por Docker. PostgreSQL: 19.76–20.31 MiB y 0.00–0.01 %. Muestras sin generador de carga, no prueba de capacidad máxima. Las cuotas conjuntas de 768 MiB no representan el consumo total de Windows/WSL.
- Cuotas inspeccionadas: API 0.5 CPU/256 MiB/100 PIDs y PostgreSQL 1 CPU/512 MiB/100 PIDs; cgroup de API confirmó `memory.max`, `cpu.max` y `pids.max`. No se configuraron cuotas de espacio, IOPS o ancho de banda; R03 continúa parcial.
- [Prueba real de red](../evidencias/local/etapa-04-recuperacion.json): API resuelve/conecta a PostgreSQL; base en red interna sin puerto host; API solo en loopback:8010. Una sonda conectada únicamente a entrada no pudo resolver `postgres` ni conectar directamente a su IP en 5432. La sonda queda conservada y detenida.

### Recuperación independiente comprobada

- Nuevo `infraestructura/recuperacion/compose.yaml` y `scripts/verificar_recuperacion_local.py`. Se verificó primero que el volumen destino fuera nuevo y distinto de `inudi-local-postgres`.
- API principal pausada, SQL lógico consistente exportado a `datos/respaldos/inudi-20261207T152832262467Z.sql` y SHA-256 validado: `20f136cae021435451697cb643e6554794cc03229cd61bb254650446575907f9`. Se guardó snapshot y se pausó PostgreSQL principal durante el ensayo.
- Proyecto independiente `inudi-recuperacion-20261207152817046159`, con redes, contenedores, logs y volumen propios; la copia no montó el volumen principal. Restauración SQL transaccional, comparación de filas completas de 3 cursos, 28 alumnos, 28 matrículas y un registro de migración, más tres secuencias/checksum de migración: iguales.
- API de la copia construida/iniciada en localhost:8011; pantalla HTML, `/ready` y catálogo correctos. Tiempo observado desde crear PostgreSQL de copia hasta API saludable: **23.405 segundos**. Excluye backup previo y cierre; no es RTO empresarial garantizado.
- Se registraron un alumno y una matrícula ficticios **solo en la copia**, con IDs 48/48, y se rechazaron ambos duplicados HTTP 409. La copia final tiene 29 alumnos y 29 matrículas, exportados a [SQL propio](../datos/recuperacion/20261207152817046159/respaldo-recuperado.sql), SHA-256 `b2f579f5f09b2923911d000284f9ea9531cffc6f14b1a85cd21c0b9bbc2db9bd`.
- Copia exportada y detenida, con contenedores/volumen conservados. Principal reanudado y saludable en 8010, mismo volumen y todas las tablas/secuencias intactas. No hubo nuevos alumnos/matrículas en el principal.
- [Resultado aprobado sin errores de cierre](../evidencias/local/etapa-04-recuperacion.json); [comandos y salidas](../datos/recuperacion/20261207152817046159/comandos.jsonl), snapshots, configuración ficticia, logs y datos nuevos conservados en `datos/recuperacion/20261207152817046159/`.
- Es una recuperación manual en otra instancia local con Docker ya instalado e imágenes/caché disponibles. No se reinstaló Windows/Docker, no se simuló pérdida física ni se completó R09 de recuperación automática. No se repitieron las 34 pruebas anteriores para generar más datos; se ejecutó el ensayo específico de este paso.

### Decisiones, documentación y cierre

- D027/D028: operación secuencial para reducir concurrencia de servicios y ensayo con volumen nuevo, exportación de la copia y reanudación del principal. No se presume capacidad para Kubernetes/Spark/monitoreo simultáneos.
- Nuevo [detalle de recursos, límites, recuperación y modos de operación](RECURSOS_Y_RECUPERACION_LOCAL.md). Alineados README, plan, configuración, arquitectura, especificaciones, decisiones, matriz, índice y documentación de sistema/datos/scripts/infraestructura/evidencias.
- Paso 4 concluido dentro del alcance descrito. Siguiente paso 5: piloto Kubernetes local, con mediciones nuevas y cuotas; R03 sigue parcial y los pasos 5 a 10 siguen pendientes.
- [Revisión de cierre](../evidencias/local/etapa-04-revision-final.json): sintaxis de scripts, enlaces locales, integridad de SQL/snapshots, copia detenida y principal saludable. Se audita también cobertura total de archivos. Las líneas finales de `pg_dump` y espacios de salidas brutas se conservan; no se normalizan los respaldos.
- Sincronización: exportación actualizada del principal, `git add -f -A -- .`, auditoría `scripts/verificar-versionado.ps1`, revisión de código/documentación, commit, push y comparación del hash remoto. Se suben también los SQL de la copia, logs, configuración y temporales; sin `.gitignore` ni exclusiones.

## 2026-12-07 - Paso 5: Kubernetes local ajustado a esta PC

### Implementación y recursos

- Solicitud: configurar Kubernetes local, considerar recursos, registrar y subir todos los archivos sin `.gitignore`.
- Se consultaron las referencias oficiales y publicaciones de k3d/K3s. k3d 5.9.0 Windows amd64 se descargó y verificó por SHA-256 `49d0b9c796f5b8ba6f58a1dd5469e8b7b34bf9b6ce9078633eedb2789680a034`; binario, checksums, licencia y origen conservados en `herramientas/k3d/v5.9.0/`. Manifiestos de publicaciones en `tmp/kubernetes/`.
- K3s 1.37.3+k3s1 fijado por digest `sha256:80bfd663457d6bab8f12c97a6023bd681ceca2a3e9de8279e995665a33a2b956`; un nodo `k3d-inudi-server-0` de 2 CPU/2.5 GiB, sin agentes. Proxy de entrada `k3d-inudi-serverlb` limitado a 0.25 CPU/64 MiB/64 PIDs. Desactivados Traefik, ServiceLB, metrics-server, local-storage y Gateway API CRDs del piloto.
- Se conservaron Minikube `actividad11` detenido y kubeconfig global: hash `026ef3ce3b62233d2f908e061e935374543810ca2ed0e0d0185db9702775721a` sin cambios observados. Se usa kubectl del nodo, sin cambiar contextos globales ni ajustes WSL.
- Deployment de dos API, cada una con request 100m/96 MiB y limit 400m/192 MiB; startup/readiness/liveness, preStop de 3 s, usuario 1000, raíz de solo lectura y sin token de ServiceAccount. ResourceQuota y NetworkPolicy con denegación por defecto.
- PostgreSQL principal continúa en Compose y volumen `inudi-local-postgres`; la API Compose queda detenida al usar Kubernetes. Service/EndpointSlice y permiso al IP/5432 se generan al iniciar. Entrada de aplicación loopback:8010; API Kubernetes loopback:6550. No se publicó PostgreSQL ni se creó otra fuente de negocio.
- API/imagen actualizada a 0.4.0, sin cambiar contratos de negocio; encabezado `X-INUDI-Instancia` y campo `instancia` de logs. Un archivo por pod en `datos/logs/kubernetes/`, conservado tras su sustitución/parada.
- [Tres muestras reales](../evidencias/kubernetes/recursos.json): nodo con sus pods 627.7–629.1 MiB, proxy 12.61 MiB y PostgreSQL 45.13–45.36 MiB; suma simultánea 685.44–687.07 MiB. Windows libre 765.4–786.1 MiB en esas muestras. No se suman dos veces los pods al nodo, ni se interpreta como consumo máximo de Windows/WSL.
- Cgroup API confirma 192 MiB/400m; no se configuraron PIDs por pod, cuota de espacio de hostPath, IOPS o tasa de red. R03 sigue parcial. No se afirma que toda la pila con Spark/monitoreo quepa a la vez.

### Pruebas ejecutadas y persistencia

- [Verificación Kubernetes aprobada](../evidencias/kubernetes/verificacion-actual.json): 51 respuestas HTTP con estado esperado e instancia; 30 consultas repartidas 18/12 entre las réplicas; recursos de pantalla, registro y consultas correctos.
- Sonda sin etiqueta de la API bloqueada hacia PostgreSQL; definición, logs y objeto terminado conservados. Acceso positivo comprobado mediante consultas/altas desde las API.
- Log del pod `matriculas-777b97996-68bkt` guardado antes de eliminarlo; el controlador lo sustituyó y se observaron dos pods listos en 8.622 s. Diez consultas durante la prueba respondieron HTTP 200. Se compararon filas y secuencias completas antes/después; matrícula conservada y duplicado rechazado.
- SQL del ensayo Kubernetes restaurado en una base independiente del mismo PostgreSQL: cuatro tablas y tres secuencias iguales. Después se ejecutaron nuevamente los [34 casos de API](../evidencias/local/etapa-02.json) sobre las réplicas, incluida concurrencia y otra restauración completa.
- La sesión añadió cuatro alumnos/matrículas ficticios en el principal: uno de cada uno del ensayo Kubernetes y tres de cada uno de regresión. Total al terminar pruebas: 3 cursos, 32 alumnos, 32 matrículas y un registro de migración. Se conservan datasets y todos los SQL; no se tocaron migraciones aplicadas ni los datos exclusivos de la copia del paso 4.
- Se comprobaron parada/reanudación del clúster y `scripts/detener-local.ps1` seguido de inicio Kubernetes: mismo PostgreSQL, filas/secuencias intactas, entrada 8010 y dos pods saludables. Kubernetes queda activo y API Compose detenida. Los scripts de cierre y sincronización exportan también el estado del clúster.

### Incidencias resueltas, documentos y cierre

- La descarga Python del asset falló por la cadena TLS; se usó el almacén de certificados de Windows y SHA-256 oficial, sin desactivar validación. k3d rechazó puertos con `--no-lb`; se utilizó su proxy estándar con cuotas pequeñas. Tras un rollout, el NodePort aún no respondía en el primer intento; se añadió espera explícita de localhost `/ready` al inicio. Se conservaron intentos fallidos/errores, y solo la ejecución aprobada se marca como tal.
- Decisiones D029–D031, nuevo [manual Kubernetes](KUBERNETES_LOCAL.md), configuración, arquitectura, especificaciones, matriz, plan, índice y documentación de operación/versionado alineados. Reglas permanentes actualizadas para conservar la única base y los contextos ajenos.
- Paso 5 concluido. R04 probado; R09 parcial por sustitución básica de pod. El paso 8 completo aún requiere carga, escalado, monitoreo y criterios integrados; no se probó pérdida física de la PC. Siguiente paso 6: dataset/Spark/reportes con recursos medidos antes de integrarlos.
- [Revisión final](../evidencias/kubernetes/revision-final.json): sintaxis Python/PowerShell, SHA de herramienta/SQL, enlaces, dos pods saludables, 32 alumnos/matrículas, volumen principal, guardia contra API Compose simultánea y kubeconfig global sin cambios, comprobados.
- Cierre: exportación actualizada, `git add -f -A -- .`, auditoría `scripts/verificar-versionado.ps1`, commit/push y comprobación remota. Se incluyen también binario, configuración, logs, estados, eventos, SQL, datasets y temporales; sin `.gitignore` ni exclusiones.

## 2026-12-07 - Presentación del sistema y paso 6: Spark y reportes

### Regla solicitada y cambios de presentación

- El usuario indicó que etiquetas internas como «Laboratorio local», «Prototipo académico», nombre de nuestra asignatura, versiones editoriales, referencias a IA/asistentes y notas entre nosotros no deben aparecer en pantallas, procesos visibles, informe, diapositivas ni capturas de entrega. INUDI Perú puede mantenerse. D032 y [Normas de presentación](NORMAS_PRESENTACION.md) registran la regla; AGENTS e índice del informe alineados. No se han creado aún informe/diapositivas finales.
- Retiradas etiquetas de sidebar, cabecera, pie y catálogo; identidad INUDI Perú/Gestión académica. Eliminada versión de URLs de recursos y metadatos del resumen/salud; Swagger, ReDoc y OpenAPI públicos deshabilitados. Las referencias técnicas permanecen en configuración interna para reproducción.
- Migración 003 nueva, sin editar SQL aplicado: códigos INV-001/GPR-001/ADT-001 y descripciones de cursos neutrales; nombres/correos de alumnos generados anteriores normalizados conservando IDs, matrículas y claves foráneas. Se conserva el SQL previo. Los verificadores futuros usan nombres de personas ficticias, sin etiquetas del trabajo. No se conectó INUDI real.
- [Revisión en navegador](../evidencias/presentacion/revision-navegador.json): cuatro vistas, formularios sin guardar registros y actualización del reporte; sin notas internas/desborde en 1868 px ni errores de consola observados. Nuevas capturas en `evidencias/presentacion/`. Histórico, PDFs, capturas y respaldos anteriores conservados como trabajo interno; no se reutilizan en la entrega como pantallas actuales.

### Implementación analítica y resultado real

- Nuevo `sistema/analitica/`: exportación CSV y PySpark; `infraestructura/spark/compose.yaml`, `config/spark.env` y `scripts/procesar_analitica.py`. Imagen oficial Apache Spark 3.5.10/Java 17/Python 3 fijada por digest; fuentes técnicas y configuración en [Analítica y reportes](ANALITICA_Y_REPORTES.md).
- Dos fuentes separadas: corte de matrículas y solicitudes registradas en este entorno, y escenario generado reproducible con semilla 20261207, 100 000 matrículas/200 000 solicitudes. Cada entrada tiene SHA-256 y referencia independiente Python. Las cifras generadas no se importan a la base de negocio ni se presentan como actividad del sistema/clientes.
- Aplicación/Kubernetes pausados durante el cálculo, PostgreSQL conservado. Master, dos Workers y driver en red interna sin puertos host; ocho particiones por entrada y `MEMORY_ONLY`. Se guardan datasets, referencias, agregados, planes/linaje, eventos, REST, DAG, muestras y logs en `datos/analitica/<ejecucion>/`; temporales de Workers en `tmp/spark/`.
- Primer intento `20261207T162044108323Z` no aprobado: Java agotó 180 hilos/PIDs, sin OOM kill de Docker. Se conservó el log y se detuvo el driver bloqueado; el script reanudó Kubernetes. Ajuste a 320 PIDs, `ActiveProcessorCount=2` y AQE deshabilitado. No se oculta ni elimina el intento fallido.
- [Segundo intento aprobado](../evidencias/analitica/ejecucion-actual.json), `20261207T162536931468Z`: worker-1 completó 240 tareas y worker-2 159, ninguna fallida. 68 etapas enviadas, 32 trabajos; REST incluye también 40 etapas omitidas por reutilización. Cuatro entradas con 32/32 particiones en caché, 4 685 086 bytes en memoria y cero caché en disco. Tiempo entre eventos Spark: 84.762 s, sin incluir preparación/cierre. Ambas fuentes coinciden exactamente con las referencias.
- 22 muestras Docker, suma simultánea entre 543.07 y 1437.87 MiB; picos individuales: Master 157.7, Workers 423.1/405.3, driver 423.5 y PostgreSQL 49.01 MiB. Kubernetes estaba detenido. No representa consumo completo de Windows/WSL, prueba de capacidad máxima ni integración simultánea con monitoreo.
- Corte operativo publicado: **35 matrículas, 310 solicitudes y 135 respuestas HTTP >=400**, con incidencias deliberadas de pruebas. Matrículas por curso: 30/4/1. No son clientes de producción ni indicador de disponibilidad empresarial. La aplicación posterior al corte no cambia esas cifras hasta recalcular.
- Nueva migración 004: `analisis_ejecuciones` con referencia/corte, resumen/origen JSONB y fecha de publicación. Router `GET /api/v1/reportes` y pantalla `#reportes`: métricas, cursos, horas Lima e incidencias. Actualizar consulta el último corte, no dispara Spark. Referencias técnicas internas de API/imagen actualizadas a 0.5.0.

### Verificación, persistencia y cierre

- Regresión de 34 casos de API aprobada tras las migraciones y cambios de presentación: restricciones SQL/correo, duplicados concurrentes, filtros y restauración. Añadió tres alumnos/tres matrículas ficticios al principal: 35 de cada uno; cursos conservan IDs. Salida en `evidencias/local/etapa-06-regresion-api.txt`.
- Respaldo del reporte `datos/respaldos/inudi-20261207T162753776291Z.sql`, SHA-256 `72cd2aa42d84bb49cf2f157508aa891bd1c19ca8bbc26a0da475e933743d833b`, restaurado en base independiente `inudi_analitica_20261207t162536931468z`: cinco tablas/cuatro secuencias iguales. No se reinició ni sustituyó el volumen principal.
- [Verificación de archivos y HTTP](../evidencias/analitica/verificacion-http.json): SHA de CSV, ambas referencias, dos ejecutores, caché, reporte servido igual a salida Spark, salud/disponibilidad y metadatos públicos deshabilitados. Sintaxis Python/JavaScript revisada; auditoría final de enlaces/Git en `evidencias/analitica/revision-final.json`.
- Spark queda detenido, PostgreSQL principal y Kubernetes con dos API reanudados en 8010. La API Compose sigue detenida. No se cambió kubeconfig global, no se inició Minikube ni se crearon recursos de nube. El cálculo introduce mantenimiento de la aplicación; no hay ejecución continua ni reanudación automática de Spark ante pérdida de la PC.
- D032–D035, plan, matriz, arquitectura, especificaciones, configuración, índice y documentación de operación alineados. **Paso 6 concluido; siguiente paso 7, Prometheus/Grafana.** R05/R06 probados en esta PC; monitoreo, escalado, carga/fallo integrados, comparación física/cloud y entregables siguen pendientes. La diferencia con el despliegue cloud de la guía se conserva sin asumir aceptación docente.
- Cierre de sincronización: SQL actualizado `inudi-20261207T163610555470Z.sql`, SHA-256 `4b55732ba7bdce2ef00c3c78f9f0d734692739f610184fd60c3aa74ab6929f2a`; no hubo cambios de filas/secuencias después de la restauración comprobada. Exportación Kubernetes, `git add -f -A -- .` y auditoría: **416 archivos locales/416 incluidos, 142.56 MiB**. 113 SQL/CSV/PDF/binarios/capturas/CRC idénticos byte a byte al índice; 205 enlaces válidos y formato del código/documentación revisado. Commit/push y comprobación de igualdad con remoto. Se incluyen también intentos fallidos, eventos, temporales y logs, sin `.gitignore` ni exclusiones.

## 2026-12-07 - Paso 7: Prometheus y Grafana en esta PC

- Solicitud: configurar seguimiento según recursos de esta PC, registrar todo y subir todos los archivos sin `.gitignore`. Decisiones D036–D038; [operación y alcance](MONITOREO_LOCAL.md). Se mantienen ejecución local y reglas de presentación.
- Imágenes oficiales fijadas por digest: Prometheus 3.16.0, Grafana OSS 13.3.2 y Blackbox 0.30.0; publicaciones/metadatos conservados en `tmp/monitoreo/`. La consulta GitHub de publicaciones recibió límite 403; se verificaron etiquetas/digests en Docker Hub y documentación oficial, sin desactivar TLS. API/imagen interna 0.6.0, con `prometheus-client==0.26.0` fijado en requisitos/lock. No se muestran versiones ni notas del trabajo en las pantallas.
- Instrumentación por API en puerto interno 9000: contadores por método/plantilla/estado, histograma de duración hasta generar respuesta, última conexión SQL y CPU/RAM cgroup. Sin correo, alumno ni IDs de URL en etiquetas; salud y readiness no inflan actividad. No se cambió interfaz, esquema ni restricciones de negocio.
- Prometheus descubre las dos réplicas y recoge métricas individualmente vía API server/TLS, con RBAC de lectura en `inudi` y cuenta de servicio en `observabilidad`. Sin socket Docker. La credencial se regenera y transfiere por stdin a tmpfs, sin archivo host ni valor en trazas/Git; manifiesto/procedimiento y CA pública quedan versionados. No existen archivos host ignorados por este mecanismo.
- Compose con redes de métricas/entrada/k3d; puertos solo loopback 9090/3010. Prometheus 192 MiB/0.30 CPU/80 PIDs; Grafana 256 MiB/0.50 CPU/100 PIDs; Blackbox 32 MiB/0.10 CPU/40 PIDs. Scrape 15 s/timeout 5 s, retención 24 h/128 MB de bloques y WAL 16 MB; la retención no constituye cuota dura de disco. Grafana Viewer de lectura, credenciales ficticias de administración versionadas y diez paneles aprovisionados. No se crearon cuentas, créditos ni despliegues externos.
- Incidencias conservadas: Grafana alcanzó 100 PIDs iniciando fuentes empaquetadas no usadas; se deshabilitaron esas fuentes y mantuvo Prometheus. Scrape 403 por capturas incorrectas de namespace/nombre: se corrigió regex, sin ampliar permisos. Grafana interno respondía pero Docker no publicaba 3010 desde su única red interna: se añadió red de entrada con binding loopback. Logs del primer arranque e intentos fallidos conservados. Se corrigió además la codificación de acentos del plan, alterada en la edición anterior.
- [Verificación funcional aprobada](../evidencias/monitoreo/verificacion-actual.json): **60 consultas de lectura** (48 HTTP 200 y 12 HTTP 404 esperados), seis objetivos saludables, dos series CPU/RAM/base, contadores y p95 positivos, plantilla de URL sin ID. Diez paneles guardados; consulta real del backend Grafana devolvió dos series. Sonda negativa a una ruta inexistente devolvió `probe_success 0`. No es una prueba de capacidad máxima ni completa carga/escalado/fallo del paso 8.
- Datos de negocio antes/después iguales: cinco tablas/cuatro secuencias, 3 cursos, 35 alumnos, 35 matrículas, 3 migraciones y un reporte. No se añadieron alumnos/matrículas ni se alteró el corte Spark. La actividad de las consultas queda en logs posteriores a ese corte.
- Respaldo consistente de seguimiento con Prometheus/Grafana detenidos: archivo completo TSDB/WAL y SQLite `datos/respaldos/monitoreo/20261207T171229868148Z/monitoreo.tar.gz`, SHA-256 `a6a56552088f747aef1bb2ffa7b65f3c78a0e3eff95b33fb6d1030ecf927b9b3`, cuatro archivos en 247 022 bytes comprimidos. Incluye binarios preasignados completos; gzip evita sobrepasar límites de archivo sin omitir datos.
- Restauración en **volúmenes nuevos** y perfil independiente `datos/recuperacion/monitoreo/20261207T171155116394Z/`: SHA individual de todos los archivos igual, Prometheus/Grafana saludables en 9091/3011, consulta histórica al mismo instante y dashboard idénticos. La copia final también se archivó completa y quedó detenida, con volúmenes/auxiliares conservados; el principal se reanudó. No se copiaron bases mientras escribían ni se eliminó contenido.
- [Tres muestras](../evidencias/monitoreo/recursos.json): seguimiento 212.59–214.26 MiB; total simultáneo de contenedores 901.33–902.38 MiB; Windows libre 1041.62–1058.50 MiB. No se suman de nuevo los pods ya incluidos en el nodo. Límites conjuntos de nodo/proxy/PostgreSQL/seguimiento 3616 MiB frente a 3.74 GiB visibles en Docker; no equivalen a reservas ni garantizan capacidad futura. Spark queda detenido y se ejecuta por turnos.
- Inicio/cierre Kubernetes, cierre general y sincronizador integran exportación/pausa/reanudación de seguimiento. [Cierre/reinicio probado](../evidencias/local/etapa-07-cierre-reinicio.txt): mismo PostgreSQL y dos API saludables, Prometheus/Grafana reanudados. Fallar seguimiento no detiene una aplicación Kubernetes saludable. Spark no se repitió: sus mismas llamadas de cierre/inicio pasan por estos puntos comprobados.
- **Revisión visual/capturas pendientes**: navegador integrado no disponible; al intentar Chrome nativo la herramienta detuvo control porque no pudo determinar con certeza la URL. No se realizaron más acciones UI ni se fabricaron capturas. [Limitación registrada](../evidencias/monitoreo/revision-visual.json). API de Grafana, fuente y datos sí se probaron; no se afirma haber inspeccionado visualmente los gráficos.
- Alineados especificaciones, arquitectura, configuración, matriz, plan, índice, decisiones y documentación de operación. Paso 7 implementado y probado por API; siguen revisión visual/capturas, paso 8, comparación física/cloud y entregables. No se afirma disponibilidad ante fallo físico, escalado, alertas ni instrumentación continua de Windows/PostgreSQL/Spark.
- Auditoría final: **500 archivos locales/500 en Git, 147.58 MiB**, 233 enlaces locales válidos; 124 binarios/SQL/CSV/capturas/CRC/archivos gzip idénticos byte a byte al índice. SQL actualizado `inudi-20261207T172146473327Z.sql`, SHA-256 `727ef564abb05b8d57aa2fbc7594ddb7c3c6130736b680c8c1a07c1fa5b6ea07`; cinco tablas/cuatro secuencias siguen iguales a la copia validada.
- Cierre: exportaciones actualizadas de PostgreSQL y seguimiento, SHA de archivos/SQL/archivos comprimidos, sintaxis Python/JavaScript/PowerShell, enlaces y estado comprobados en `evidencias/monitoreo/revision-final.json`; `git add -f -A -- .`, auditoría completa, commit/push y comparación con remoto. Se incluyen también errores, metadatos descargados, logs, credenciales ficticias, copia final y temporales; sin `.gitignore`, exclusiones ni limpieza.

## 2026-12-07 - Paso 8: carga, escalado y recuperación; capturas y memoria

- Solicitud inicial: pruebas de carga, escalado y fallo en esta PC, registrar y subir todo sin `.gitignore`. Durante el trabajo el usuario añadió capturas para el informe y autorizó cerrar aplicaciones/procesos no usados. No se sustituyeron esos objetivos por la última aclaración.
- [Protocolo previo](PROTOCOLO_CARGA_Y_FALLO.md) y `config/pruebas/carga.json`: 12 solicitudes/s, ocho operaciones máximas, timeout 3 s, fases 20/60/90/75/135 s. Criterios previos: errores <=1 %, p95 <=1000 ms, envíos >=90 % del objetivo y recuperación <=60 s. Margen Windows 512 MiB para crecer/384 MiB para continuar, nodo máximo 2048 MiB. Copia/hash de protocolo y parámetros por ejecución, sin modificar resultados fallidos para aprobar.
- Nuevo controlador `scripts/escalado_local.py`: consulta Prometheus, ventana de tasa de un minuto, subida sobre 6/s durante 15 s, bajada bajo 1/s durante 45 s y enfriamiento 60 s. Solo 2–3 réplicas con cuotas existentes. No se instaló HPA ni otro servicio; no queda un controlador residente. Nuevo `probar_carga_local.py` coordina lecturas, registro concurrente, muestras, escalado, fallo y SQL; nuevo `graficar_pruebas.py` elabora figuras de datos, sin inventar capturas de interfaces.
- Primer intento `20261207T183128422204Z` abortado por memoria inicial: unos 442 MiB frente a 512 requeridos. No llegó a crear registros ni tráfico. Resultado, protocolo, parámetros, snapshots, SQL y salida fallida conservados. Se pausó Grafana, manteniendo Prometheus/Blackbox y los mismos umbrales; memoria libre observada después: unos 899 MiB. Grafana se reanudó al cerrar el segundo intento.
- Autorización adicional para cerrar apps: se cerraron **17 procesos de Brave**, con [registro](../evidencias/carga/liberacion-memoria.json) de Windows libre **574.18→1100.41 MiB**. Ocurrió durante escalado. No se cambió WSL ni se detuvieron servicios de negocio, Docker, antivirus o la aplicación de trabajo. Esta variación del entorno se declara; no se atribuye ninguna diferencia de latencia exclusivamente al número de réplicas.
- [Ensayo aprobado](../evidencias/carga/resultado-actual.json), `20261207T183318730499Z`: 2700 lecturas sin errores inesperados ni reintentos. Dos réplicas: 720 solicitudes/60 s, p95 47 ms y p99 62 ms. Escalado habilitado: 1080/90 s, p95 47 ms y p99 63 ms. Interrupción: 900/75 s, p95 63 ms y p99 265 ms. Lecturas mezcladas de catálogo, alumnos, matrículas, reportes y matrícula de prueba; no se midió capacidad máxima ni usuarios empresariales.
- Escalado automático **2→3** a las 13:35:04 Lima con 12.134 solicitudes/s observadas; tres réplicas listas y atendiendo según encabezados de instancia. Retirada la carga, **3→2** a las 13:39:10 con tasa 0/s. Decisiones, métricas y pods quedan en `controlador.jsonl`, `muestras.jsonl` y trazas Kubernetes.
- Fallo: logs guardados y eliminación forzada de `matriculas-67c9f497b5-6kgc4`, UID `a2de992f-32be-4f1a-bf4f-ccd154caae79`, a las 13:36:30. Kubernetes creó otro UID y se observaron tres pods listos en **16.668 s**. **200 lecturas HTTP 200** iniciadas durante ese intervalo; cero errores. La eliminación forzada no confirma por sí sola el instante de fin del proceso físico; se describe como reconciliación de pod y disponibilidad observada, sin afirmar corte eléctrico, HA física o RTO garantizado.
- Snapshot de cinco tablas/cuatro secuencias idéntico antes/después del fallo, cuando solo había lecturas. Matrícula íntegra. Antes se registró un alumno ficticio, Elena Rojas Salazar, y ocho matrículas concurrentes del mismo par dieron una creación/siete 409; después otros ocho duplicados dieron 409. Se conservó un alumno/matrícula nuevos: **36 de cada uno**. Todas las filas anteriores y el reporte analítico quedaron intactos; el reporte sigue siendo su corte fechado de 35, sin recalcular Spark.
- Respaldo probado `datos/respaldos/inudi-20261207T183951326644Z.sql`, SHA-256 `3aca5bdf62d82a9664f7998202abdd21afe9c00b854bba8071ff6316724cbd5f`, restaurado en `inudi_carga_20261207t183318730499z`: cinco tablas/cuatro secuencias iguales. Inserciones duplicadas fuera de la ventana de fallo pueden adelantar secuencias sin nuevas filas; no se presentan como corrupción. No se reinicializó el volumen ni se editó una migración aplicada.
- 76 muestras: Windows libre mínimo **448.32 MiB** y nodo máximo **646.4 MiB**; contenedores simultáneos **690.49–794.51 MiB** con Grafana pausado, sin sumar otra vez los pods incluidos en el nodo. Máximo CPU nodo muestreado 132.09 % de un núcleo frente a límite de dos núcleos. Son observaciones acotadas, no máximos generales ni todo el consumo de Windows/WSL. Spark permaneció detenido.
- Capturas reales en `evidencias/carga/capturas/`: inicial, carga/escalado, tráfico/recuperación, estadísticas cargando, estadísticas completas y estado posterior. **Se conservan las seis**; la cuarta es de espera y no debe usarse para mostrar valores, la quinta sí. Se obtuvieron con control nativo de Docker Desktop; no muestran directamente el número de pods.
- Tres figuras en PNG y SVG desde JSONL: comportamiento, CPU y respuestas/latencia. Se inspeccionó visualmente la figura de comportamiento; fuentes, dependencia, caché local y [índice](../evidencias/carga/indice-figuras.json) conservados. Figuras con identidad INUDI Perú sin notas del desarrollo ni versiones editoriales. No se confunden con capturas de Grafana.
- Captura Grafana pendiente: navegador integrado no disponible; Chrome permitió leer inicialmente la ventana, pero el control volvió a detenerse al no determinar con certeza su URL. No se continuó con UI después de ese bloqueo ni se fabricaron capturas del panel. Las capturas Docker/figuras solicitadas sí están guardadas y enlazadas en [detalle de pruebas](PRUEBAS_CARGA_Y_RECUPERACION.md).
- D039–D042, instrucciones, configuración, arquitectura, especificaciones, matriz, plan, índice y documentación de operación alineados. **Paso 8 probado en alcance local acotado.** R08/R09 tienen pruebas con límites; no se afirma fallo de Worker Spark, caída PostgreSQL/PC, alertas, escalado permanente ni despliegue cloud. Siguientes pasos: diseño/comparación empresarial y entregables, más inspección visual Grafana pendiente.
- Auditoría final: **585 archivos locales/585 incluidos, 160.59 MiB**, 273 enlaces locales válidos y 141 binarios/SQL/CSV/capturas/figuras/CRC/archivos gzip idénticos byte a byte al índice. SQL de cierre `inudi-20261207T185227462038Z.sql`, SHA-256 `8ee53cc4b93637dccd3fb34909d300a0aee16b4a8185b6732c939053843913c9`; no hubo cambios posteriores de filas/secuencias respecto de la copia restaurada y validada. Historial completo de seguimiento archivado con servicios detenidos, ocho archivos en gzip de 2 129 437 bytes, SHA-256 `47b07bf9ade92098f4eafcc0882acd9b09a021a1a211d3e400bd3d4b5824277f`. Dos API listas, Grafana activo y seis objetivos saludables comprobados.
- Cierre: verificar fuentes, archivos/capturas/figuras, enlaces, salud, datos y respaldos; exportar también historial TSDB/WAL/SQLite; `git add -f -A -- .`, auditoría completa, commit/push y comparación con remoto. Se incluyen intentos fallidos, datos, SQL, muestras, logs, capturas y temporales; sin exclusiones ni limpieza. Revisión final en `evidencias/carga/revision-final.json`.

## 2026-12-07 - Paso 9: diseño empresarial y comparación documental

- Solicitud: preparar data center y comparación técnica/económica con nube, sin desplegar nada; conservar archivos, bitácora y subida completa sin `.gitignore`. D043–D045 registran alcance confirmado y arquitectura propuesta. La ejecución real continúa en esta PC; no se compró hardware ni se crearon cuentas/recursos externos.
- [Diseño físico](DISENO_DATA_CENTER.md): escenario supuesto con media inicial 2 solicitudes/s, pico 50/s y crecimiento 30 % anual; pico de cierre a 36 meses 109.85/s. No son estadísticas reales de INUDI ni capacidad validada por el ensayo anterior de 12/s.
- Tres hosts 1U de referencia, 8 núcleos/64 GiB físicos, cada uno con VM 8 vCPU/32 GiB. Presupuesto lógico normal 17.5 CPU/75 GiB sobre 24/96; al perder un host, se pausa Spark y transacciones requieren 10.5 CPU/37 GiB sobre 16/64. Propuesta de PostgreSQL replicado, control con consenso y exclusión del antiguo primario; **no implementada sobre la base actual**. El tercer PostgreSQL espera recuperar un tercer dominio físico.
- SSD espejo, discos lógicos, reservas de logs/métricas y 1344 GiB de copias con margen dentro de una envolvente de 2 TiB. Dos caminos 10 GbE, firewalls e ISP redundantes, segmentos de gestión/DMZ/nodos/copias y políticas dentro del clúster. Rack 24U y sala hipotética 3 × 3 m; compatibilidad, inmueble y cotizaciones pendientes.
- Potencia supuesta IT 525 W medios/900 W pico. Cada UPS debe cubrir 1125 W/1250 VA con margen; referencia 2200 VA/1980 W. Energía preliminar de batería 413.60 Wh/ruta para 15 min; **autonomía del modelo no validada**, requiere curva/ensayo. Generador y dos climatizadores 9000 BTU/h propuestos; calor calculado 5110.80 BTU/h. Recinto 837.73 W medios, 611.54 kWh/mes; tarifa USD 0.18/kWh es hipótesis, no recibo ni tarifa peruana comprobada.
- [Comparación](COMPARACION_TECNICA_Y_ECONOMICA.md): Azure East US Linux PAYG, tres VM D8s_v5 en tres zonas, discos P15/E6, balanceador, NAT zonales, IPv4, backup Hot GRS, salida de datos y administración. Misma carga y horizonte, sin equiparar núcleos físicos/vCPU ni una sala/tres zonas. Modelos IaaS y objetos explicados; no se contrató CaaS/PaaS ni se construyó nube híbrida. GRS asíncrono no garantiza por sí solo el RPO regional.
- [Fuentes](FUENTES_DISENO.md): 15 entradas de documentación/fabricante/comercio y supuestos; nueve respuestas JSON públicas archivadas, 13 medidores seleccionados con unidades/vigencia. Se excluyen Windows/Spot/Low Priority, montajes compartidos y antiguos medidores entre zonas; documentación vigente indica transferencia entre zonas sin cargo. Cool GRS y consultas sin precio utilizable se conservan. Georreplicación usa reserva de USD 18/mes, no tarifa específica verificada.
- [Cálculo reproducible](../scripts/calcular_diseno.py), [parámetros](../config/diseno/escenario.json), [tablas](../datos/diseno/TABLAS.md) y flujos de los 36 meses. TCO físico **USD 76 767.31**; Azure **USD 55 708.91**; diferencia **USD 21 058.40**. Antes de impuestos/transporte y con mayoría del CAPEX por cotizar; no son gastos efectuados. Se incluyen instalación, energía/frío, red, espacio/custodia, mano de obra, mantenimiento, reserva de incidentes y baterías mes 30. Sin cruce de costos dentro de 36 meses; sensibilidad sin extrapolar fechas de equilibrio.
- Cuatro figuras elaboradas e inspeccionadas: topología física, rack/energía, topología cloud y costo acumulado, cada una en PNG/SVG. [Índice con origen y SHA-256](../evidencias/diseno/indice-figuras.json). Son diagramas/estimaciones, no capturas de infraestructura instalada. Texto visible con identidad INUDI Perú, sin etiquetas internas del trabajo. Figuras anteriores/capturas permanecen intactas.
- [Revisión numérica](../evidencias/diseno/verificacion-calculos.json): agregados, unidades, horas, tramos de tráfico, presupuesto por nodo y tras perder uno, selección de tarifas, reproducción sin cambios y hashes de entradas/código comprobados. Dos fallos iniciales de cálculo/selección regional se corrigieron antes de generar los resultados definitivos; no modificaron infraestructura ni datos.
- [Respaldo y cierre](../evidencias/diseno/revision-final.json): SQL `inudi-20261207T194143407671Z.sql`, SHA-256 `25bd853f5443cd61bc7c86db3f871bf1ba14aeb9d9001189303cd812814ef7f0`, restaurado en `inudi_diseno_20261207t194314636336z`. Cinco tablas/cuatro secuencias iguales al principal y a la copia validada del paso 8: 3 cursos, 36 alumnos, 36 matrículas, 3 registros de migración y 1 reporte. No cambió el negocio ni se editaron migraciones/volúmenes.
- Monitoreo archivado con servicios detenidos y reanudados: once archivos, 3 179 280 bytes comprimidos, SHA-256 `51e7301504ba11bc525cae3b4018ce101df516230d9f1e1fd36cd08f419790a9`; comprobadas todas las huellas internas. Dos API listas, Grafana activo y seis objetivos saludables. Kubeconfig global conservado. Los respaldos son cortes consistentes, no exportación continua de los servicios activos.
- README, plan, matriz R02/R10/R11/R13, arquitectura, especificaciones, configuración e índice alineados. **Paso 9 documental preparado**; informe/presentación del paso 10 e inspección visual Grafana siguen pendientes. Cotizaciones, autonomía UPS y objetivos empresariales se declaran pendientes de validación para una implementación eventual; no autorizan compras o despliegues.
- [Auditoría de archivos](../evidencias/diseno/auditoria-archivos.json): 638 archivos físicos/638 incluidos, aproximadamente 165.80 MiB; enlaces locales y sintaxis revisados, 128 binarios/SQL idénticos byte a byte al índice, sin archivos mayores de 100 MiB ni `.gitignore`. [Salida del verificador de cobertura](../evidencias/diseno/auditoria-versionado.txt).
- Cierre Git: conservar código, parámetros, documentos, respuestas públicas, cálculos, ocho imágenes, SQL, archivo completo de monitoreo, comandos y temporales. Usar `git add -f -A -- .`, auditoría de cobertura y comparación del hash local con `origin/main`; sin modificar exclusiones, remotos ni historial existente. El commit de esta sesión se identifica en el historial del repositorio.

## 2026-12-07 - Revisión previa al informe y las diapositivas

- Solicitud: comprobar que el trabajo esté correcto y preparado antes de la parte final. Se revisaron la guía original completa (cuatro páginas, texto y renderizado), matriz, plan, código, recursos publicados, persistencia, registros de Spark/carga, diseño, monitoreo y respaldos. No se generaron todavía informe ni diapositivas; no hubo contratación o despliegue externo.
- Resultado y próximos cierres en [Revisión previa](REVISION_PREVIA_AL_INFORME.md). **La base técnica permite redactar con salvedades, pero no se declara entrega lista.** R03 sigue parcial por cuotas de almacenamiento/velocidad de red; R06 se precisa con auditoría/captura del DAG en Spark UI pendiente. Grafana visual, adaptación local sin conformidad académica registrada, integrantes/fecha y entregables/demostración siguen pendientes. No se asignó nota ni porcentaje global.
- Hallazgo corregido: símbolo SVG y botón compartían `id="refresh"`. `querySelector` encontraba el símbolo y vinculaba el evento al elemento equivocado. Símbolo renombrado `icon-refresh`, referencia actualizada y botón conservado. Imagen interna 0.6.1 reconstruida/importada, con dos réplicas listas; Compose de recuperación alineado. HTML realmente servido con IDs únicos, referencias SVG válidas y botón de destino correcto; JS sintácticamente válido. El navegador no permitió repetir un clic visual, por lo que no se afirma esa prueba.
- Grafana: se reemplazaron referencias genéricas de color para disponibilidad, réplicas y p95 por sus unidades/objetivos, y se identificó falta de muestras. Se explicó CPU como porcentaje de un núcleo. No se añadió alertado ni se modificó la política de escalado. [Archivo servido](../evidencias/revision-previa/dashboard-servido.json) y [diez consultas por API](../evidencias/revision-previa/consultas-diez-paneles.json) comprobados; sin superposición en posiciones declaradas, no en una pantalla renderizada.
- `verificar_local.py` dejaba la marca OpenAPI disponible sin comprobarla. Ahora consulta `/docs`, `/redoc` y `/openapi.json` y exige 404 antes de registrar metadatos deshabilitados. Se conserva intacta la evidencia histórica de cuando ese recurso existía. La auditoría nueva comprueba esas rutas; no se ejecutó indiscriminadamente cada verificador antiguo que agrega datos o detiene servicios.
- [Auditoría actual](../evidencias/revision-previa/revision.json): rutas de negocio/recursos, rechazo 404/422, validación de entradas inválidas, coincidencia de archivos publicados, balanceo en ambas API y estado actual de PostgreSQL. Tres migraciones aplicadas mantienen SHA; restricciones de normalización/UNIQUE presentes y consultas sin duplicados. Las dos entradas POST fueron inválidas y se rechazaron antes de SQL. No se añadieron alumnos, matrículas o reportes ni se adelantaron secuencias del principal.
- Spark: SHA y referencias de los dos datasets, tareas de dos ejecutores, caché en memoria, archivos DAG y reporte servido iguales a los artefactos originales. Corte de **35 matrículas** y estado actual de **36** correctamente separados; no se recalculó Spark. Se revisó la integridad de las **2700 lecturas exitosas**, política 2→3→2 y recuperación de pod **16.668 s** del ensayo histórico; no se repitió carga/fallo ni se atribuyen esas mediciones a la nueva imagen.
- Diseño empresarial: [cálculos reproducidos](../evidencias/revision-previa/calculos-infraestructura.txt), 13 medidores y 15 fuentes, agregado/unidades, N−1 aritmético, SHA y figuras sin cambios. TCO físico/cloud conservan USD 76 767.31/55 708.91 bajo sus hipótesis; no se compró ni implementó esa arquitectura.
- Control visual: navegador conectado no disponible; el clic nativo devolvió `coordinate input geometry is unavailable` y la imagen no coincidía con la ventana seleccionada. Se detuvo ese recorrido sin usar coordenadas ajenas ni guardar contenido de otras aplicaciones. [Registro](../evidencias/revision-previa/acceso-visual.json). Se revisaron imágenes históricas de presentación corregida (cursos/reportes), distinguiéndolas de una nueva inspección; no se fabricaron capturas Grafana/Spark UI.
- Se conservaron tres intentos de auditoría no aprobados: ID duplicado real; lectura JSON con codificación Windows corregida a UTF-8; petición Grafana del auditor sin Content-Type JSON corregida. Los dos últimos no eran fallos del sistema. En la verificación del archivo Grafana se corrigió además la suposición del esquema: esta instalación guarda el panel en `resource.spec`, no en la tabla heredada vacía `dashboard`. Resultado definitivo separado de fallos y copia anterior del panel conservada en `tmp/revision-previa/`.
- [Cierre y restauración](../evidencias/revision-previa/cierre.json): SQL `inudi-20261207T200554444512Z.sql`, SHA-256 `5883eaff9736e85f42f28ce3180ec1fb0129d707c42d375deaa6291077ad911d`, restaurado en `inudi_revision_20261207t200833779112z`. Cinco tablas/cuatro secuencias iguales: 3 cursos, 36 alumnos, 36 matrículas, 3 migraciones y 1 reporte. Principal sin cambios; no se editaron SQL aplicados ni se reinicializó el volumen.
- Monitoreo exportado con servicios detenidos/reanudados: **13 archivos**, **3 795 511 bytes** comprimidos, SHA-256 `1d71f3a0e67f16f92f693db9fa39c8e12dd41e51b6502d9a87b32ed20b2d0b2f`. Huellas internas comprobadas y SQLite del archivo contiene los diez paneles actuales. Dos API actualizadas listas, Grafana activo, seis objetivos saludables y kubeconfig global intacto. No se cerraron aplicaciones del usuario ni se cambió WSL; Spark permanece detenido.
- D046–D048 y documentación de estado alineadas: README, sistema/infraestructura/scripts, configuración, arquitectura, interfaz, analítica, carga, monitoreo, plan, matriz e índice. Se conserva una sola PC, datos simulados, modos por turnos y lenguaje de dominio en el producto.
- [Auditoría de archivos](../evidencias/revision-previa/auditoria-archivos.json): **694 archivos físicos/694 incluidos**, aproximadamente **173.59 MiB**, sintaxis y enlaces locales revisados, **138 binarios/SQL idénticos** al índice y ningún archivo mayor de 100 MiB. [Cobertura](../evidencias/revision-previa/auditoria-versionado.txt) sin `.gitignore`.
- Cierre de versionado: incluir todo, también PDF/PNG derivados de lectura, SQLite extraído, SQL, archivos completos de seguimiento, intentos no aprobados, nuevos logs y temporales. Forzar `git add -f -A -- .`, auditar cobertura/archivos/enlaces y comprobar el commit contra `origin/main` al subir, sin `.gitignore` ni nuevas exclusiones. La revisión no autoriza a presentar los pendientes como hechos.

## 2026-12-07 - Cuotas de disco/red y capturas reales antes del informe

- Solicitud: completar capacidad de disco y velocidad de red, capturar Grafana y Spark UI, respetar recursos de esta PC y conservar todo en Git sin `.gitignore`. D049 registra la aclaración interna de retirar tareas administrativas y de preparación de la demostración de la planificación activa, índice y nuevas salidas; no se borran guía ni historia.
- [Configuración y límites](CUOTAS_DISCO_Y_RED.md): discos ext4 fijos de PostgreSQL/Prometheus 512 MiB cada uno, Grafana 128 MiB, API 64 MiB y Spark 1024 MiB; disco independiente de prueba 8 MiB. Dispositivos loop300–305 comprobados, sin reutilizar un dispositivo ajeno. Raíces de servicios de solo lectura, temporales explícitos y API con 16/48 MiB efímeros solicitados/límite por pod. No se modificó WSL ni se reservaron esos discos en RAM.
- [Migración](../evidencias/cuotas/migracion-volumenes.json) con fuentes detenidas y SQL previo. Se conservan los volúmenes originales. Inicio Kubernetes/Compose prepara cuotas, monta disco API y verifica el dispositivo antes de habilitar cada réplica; anotación de inicio del nodo fuerza recreación después de un nuevo arranque. Configuraciones y hooks de monitoreo/Spark/sincronización alineados con subdirectorio `data/`.
- [Prueba de disco](../evidencias/cuotas/prueba-disco.json): `ENOSPC` real en el volumen aislado, con 3 145 728 bytes conservados; no se llenaron discos de negocio. Primer verificador suponía más de 4 MiB útiles en ext4 de 8 MiB: supuesto corregido, fallo y archivo conservados.
- [Protocolo previo](../evidencias/cuotas/protocolo-red.json) y [prueba real](../evidencias/cuotas/verificacion.json): entrada/salida TBF/IFB de API a 5 Mb/s, ráfaga 32 KiB. 8 MiB por sentido medidos en 14.019/14.016 s, 4 787 128/4 787 881 bit/s; dentro del margen previo 2.5–6 Mb/s. Política temporal del puerto de prueba retirada, pod cliente completado conservado y tablas/secuencias intactas. PostgreSQL 10 Mb/s, Prometheus/Grafana 5, Blackbox 1 y procesos Spark 20, por interfaz y sentido; no se limita la red Windows ni transferencia mensual.
- [Capturas reales y procedencia](../evidencias/capturas/README.md): dos Grafana muestran sus diez paneles; Spark History conserva historial, trabajos, detalle y DAG expandido del trabajo 31/etapas 104–107, con Exchange/InMemoryTableScan/WriteFiles. Se inspeccionaron los PNG. Las capturas Grafana son anteriores a migrar los discos y Spark corresponde al corte histórico de 35 matrículas; no se presentan como rendimiento actual ni ejecución en vivo. Datos actuales: 36 matrículas.
- El control nativo se detuvo al no verificar URL y no se continuó mediante ese mecanismo. El usuario autorizó expresamente Playwright sin interfaz solo en 127.0.0.1:3010 y 127.0.0.1:18080. Rutas externas bloqueadas, manifiestos/HTML/textos y perfiles aislados conservados. No hubo imágenes fabricadas ni cambios de su contenido. Para el informe se selecciona la captura directa del elemento DAG, sin cabecera técnica de Spark.
- [Spark sobre disco acotado](../evidencias/cuotas/spark-con-cuotas.json): ejecución `20261207T212257750543Z`, aplicación `app-20261207212401-0000`, resultados iguales para carga/operación, dos ejecutores con tareas, código 0, raíces de solo lectura y TBF a 20 Mb/s. Se reprocesaron fuentes conservadas, sin publicar otro reporte ni alterar datos/secuencias. Entradas, salidas, eventos, scratch y logs se exportaron al repositorio.
- Incidencias conservadas: primer Spark abortado por `noexec` implícito de Docker en tmpfs; se añadió `exec` explícito manteniendo 16 MiB y raíz de solo lectura. El segundo cálculo terminó bien, pero su verificador examinaba un error histórico ajeno de Grafana (PID 0 durante parada) y quedó fallido. La auditoría posterior comprueba exactamente los cuatro procesos Spark sin cambiar sus cuotas/referencias y conserva el resultado fallido. Controlador corregido para omitir PID 0 y separar errores activos/históricos; logs anteriores preservados. Se corrigió además la lectura UTF-8 del verificador en Windows; el snapshot y la base no fueron alterados.
- [Revisión del sistema](../evidencias/cuotas/revision-sistema/revision.json): recursos publicados/JS, rutas y rechazos inválidos, restricciones/migraciones, balanceo, cinco tablas/cuatro secuencias, referencias Spark, registros históricos de carga/fallo y diez consultas Grafana comprobados. No se repitió la carga de 2700 solicitudes ni se atribuyeron sus mediciones a las cuotas nuevas.
- Respaldo de imágenes completo integrado: consumidores detenidos y discos desmontados; SQL, logs, TSDB/WAL/SQLite y gzip de cada ext4 con SHA del original y del comprimido en `datos/respaldos/cuotas/`. Restaurador disperso con verificación y publicación atómica del destino; nunca sobrescribe los discos principales. La capacidad útil difiere del tamaño nominal por ext4. Imágenes/cachés del motor, metadatos/administración del nodo y repositorio quedan fuera de las cuotas de datos; sin cuota IOPS ni disponibilidad ante pérdida física del host.
- [Recursos medidos](../evidencias/cuotas/recursos-cierre.json): memoria Windows ajustada; operación secuencial, sin cerrar aplicaciones del usuario, sin ampliar WSL ni iniciar nube. D049–D052 y documentación de alcance, arquitectura, configuración, plan, rúbrica, índice y operación actualizados. Informe y diapositivas se mantienen pendientes.
- Cierre: ejecutar restauración independiente de imágenes/SQL/monitoreo, revisar huellas/enlaces/sintaxis y conservar resultados, fallos y temporales. Forzar `git add -f -A -- .`, auditar cobertura y comprobar igualdad del commit local y `origin/main` al subir. El resultado del cierre se añade a continuación y el commit se identifica en el historial.

- Cierre comprobado: [restauración de seis discos](../evidencias/cuotas/restauracion-discos.json) desde `datos/respaldos/cuotas/20261207T213401245648Z`, **58,621,481 bytes** gzip en conjunto, huellas del comprimido/original iguales, `e2fsck -fn` y montajes de solo lectura aprobados. Copia independiente conservada; principales sin sobrescribir. Primer intento de la herramienta de comprobación no solicitaba explícitamente listado JSON a `losetup`; se corrigió `--list --json`, se verificó origen/ausencia de montajes antes de desacoplar solo su dispositivo de copia, y se conservaron archivo, volumen, trazas y salida fallida.
- [Último SQL restaurado](../evidencias/cuotas/restauracion-sql-ultimo.json): `datos/respaldos/inudi-20261207T213402657510Z.sql`, SHA `5cfefd1ecbabdb87b99189e5e237fa10331845de0d2b012721326d55a6575f84`, cinco tablas/cuatro secuencias iguales en `inudi_cuotas_sql_ultimo`; copia exportada también a [SQL de validación](../datos/respaldos/validacion-cuotas/inudi_cuotas_sql_ultimo.sql). Principal: 3 cursos, 36 alumnos, 36 matrículas, 3 migraciones y 1 reporte, sin cambios.
- [Archivo de monitoreo final](../evidencias/cuotas/archivo-monitoreo-ultimo.json): **24 archivos** comprobados y SQLite con diez paneles actuales, SHA `65571b353880ae54f14aa105d0de9fb51c95cddea1d9c7980e686948a98a4ddf`. La [restauración independiente de monitoreo](../evidencias/cuotas/restauracion-monitoreo.json) también pasó con sus 23 archivos del corte anterior; no se confunden ambos cortes.
- [Salud final](../evidencias/cuotas/salud-final.json): dos API listas con dispositivo 7:303, seis objetivos saludables, Grafana reanudado y kubeconfig global conservado. [Auditoría final del sistema](../evidencias/cuotas/revision-sistema/revision.json) aprobada. Solo lecturas/pruebas inválidas desde el respaldo; no hubo altas ni cambios de secuencias del principal. Se conservan también perfiles, capturas completas y elementos del DAG, fuentes duplicadas de comprobación, gzip, SQL, SQLite extraído y todos los intentos fallidos.

- [Cobertura y fidelidad](../evidencias/cuotas/auditoria-archivos.json): **1447 archivos físicos/1447 incluidos**, **366.53 MiB**, **440 enlaces locales** válidos y **469 binarios/SQL** idénticos al índice; sin `.gitignore`, archivos omitidos ni mayores de 100 MiB. Sintaxis Python, JavaScript y PowerShell comprobadas. El primer control se ejecutó después de crear su propio archivo de salida, aún no preparado; se conserva ese fallo y se volvió a forzar la inclusión completa antes de aprobar.
- Revisión de espacios aprobada para código, configuración y documentación escritos. Los logs/capturas de HTML originales conservan espacios finales del productor; no se alteran evidencias para silenciar un aviso de formato. [Salida de cobertura](../evidencias/cuotas/auditoria-versionado.txt). Preparación del sincronizador completada con SQL/monitoreo/discos y reanudación correctos. La subida se comprueba comparando `git rev-parse HEAD` y `git ls-remote origin refs/heads/main`, sin modificar remoto, historial ni exclusiones.

## 2026-12-08 - Preparación del informe solicitado por chat

- Solicitud: redactar el informe completo en la conversación, con desarrollo extenso, lenguaje natural, estructura de la guía y marcadores numerados; mostrar después las imágenes para copiar al documento. Se conserva la exclusión de anotaciones internas en entregables y el alcance realmente ejecutado.
- Guía original contrastada con extracción conservada y lectura visual de sus páginas 2/3: cinco capítulos principales, seguidos de referencias y anexos. Revisados índice, esquema SQL, configuración, mediciones, cortes analíticos, protocolo de carga, restauraciones y cálculo empresarial. No se ejecutaron nuevas pruebas ni se cambiaron servicios, base de datos o parámetros de operación.
- Se prepararon tres diagramas técnicos reproducibles (arquitectura ejecutada, modelo de información y flujo analítico), PNG/SVG, en [figuras del informe](../evidencias/informe/figuras/), revisados visualmente. No son capturas de servicios. Las imágenes originales se conservaron sin editar.
- [Inventario de 18 imágenes](IMAGENES_INFORME.md) y [manifiesto con huellas](../evidencias/informe/imagenes.json). Diferenciar capturas de gráficos calculados, ejecución histórica de nueva ejecución, y propuesta empresarial de infraestructura instalada. No reutilizar imágenes antiguas con etiquetas de preparación; no añadir datos administrativos ni referencias a asistentes al informe.
- El texto se entrega por chat por petición expresa. No se generó un PDF/DOCX ni se afirmó una paginación final verificada; la composición deberá conservar legibilidad de las imágenes. Informe escrito y formato final son estados distintos.
- Esta sesión solo modificó documentación/figuras; no operó ni cambió datos de negocio. Se validó el SHA del respaldo `datos/respaldos/inudi-20261207T213402657510Z.sql`, `5cfefd1ecbabdb87b99189e5e237fa10331845de0d2b012721326d55a6575f84`, coincidente con la restauración independiente ya aprobada. Se conservan los respaldos completos y evidencias anteriores; no se creó un volcado distinto para una tarea documental sin escrituras.

## 2026-12-08 - Presentación de INUDI Perú en Canva

- Solicitud: comprobar de nuevo la conexión y crear máximo diez diapositivas a partir del informe, con imágenes y sin textos internos. Acceso confirmado al importar ocho imágenes originales del repositorio; solicitud de diseño enviada sin publicar servicios, contratar infraestructura ni modificar datos de negocio.
- Se conservan el [contenido y alcance](PRESENTACION_CANVA.md), [recursos importados](../evidencias/presentacion-canva/recursos.json) y [solicitud técnica interna](../tmp/presentacion-canva/solicitud.txt). No se guardan tokens de sesión ni URLs temporales firmadas.
- Resultado: [presentación final en Canva](https://www.canva.com/d/U5vBy69cEh8RmYE) (`DAHdJoNdcYc`), diez diapositivas 16:9, ocho imágenes originales, texto nativo editable y notas vacías. [PDF fuente](<../entregables/presentacion/Diapositivas - Proyecto Final.pdf>), script y vistas conservados. [Revisión](../evidencias/presentacion-canva/revision.json): sin textos internos, sin nuevas mediciones.
- La generación inicial alteró etiquetas y copió una instrucción; referencia conservada como intento no utilizado en `tmp/presentacion-canva/`. Las consultas de edición con campos no expuestos se rechazaron sin cambios y se canceló su transacción. Se compuso, inspeccionó e importó el PDF con las imágenes originales. Una etiqueta «lecturas» omitida por el importador fue repuesta, inspeccionada y guardada. Relectura posterior y las diez previsualizaciones de Canva comprobadas.
- Exportación de monitoreo solicitada: el endpoint Docker Linux no estaba disponible y no se creó archivo nuevo. Se conserva la traza `evidencias/kubernetes/comandos-20261208T144143142410Z.jsonl` y se verifica el archivo anterior; no se iniciaron servicios. Esta sesión no generó datos de negocio. Se incluyen PDF, fuentes, capturas, intentos y temporales al sincronizar, sin `.gitignore`.
- Respaldo SQL existente verificado por SHA-256, coincidente con la restauración independiente anterior. Esta sesión no escribe en la base ni modifica secuencias, infraestructura o configuración del sistema.
- [Auditoría documental](../evidencias/presentacion-canva/auditoria.json) aprobada: diez páginas en PDF y Canva, ocho imágenes fuente con SHA iguales, 227 enlaces locales válidos, sintaxis Python y respaldos SQL/monitoreo comprobados. Se prepara inclusión forzada de todos los archivos y comprobación de la subida contra `origin/main`, conservando temporales e intentos sin exclusiones.

## 2026-12-08 - PDF finales y recuperación desde un clon completo

- Solicitud: revisar y versionar los PDF con sus nombres finales; asegurar que el repositorio permita levantar una copia con datos, imágenes Docker y configuración, con instrucciones dentro y fuera de AGENTS.md. [Revisión de los PDF](REVISION_ENTREGABLES.md): informe de 48 páginas y diapositivas de diez; originales conservados, observaciones de portada/maquetación separadas.
- Se archivaron las diez imágenes Linux/amd64 requeridas: API, cuotas, PostgreSQL, K3s, herramientas/proxy k3d, Prometheus, Grafana, Blackbox y Spark. [Manifiesto](../datos/imagenes-docker/manifest.json): 1 681 268 175 bytes comprimidos en 30 fragmentos de máximo 64 MiB, con ID, orden, SHA por fragmento y tar. No se incluyen imágenes ajenas al proyecto ni se modifica Git global. Los originales y todos los fragmentos se conservan mediante Git ordinario, sin `.gitignore`.
- Carga forzada de las diez imágenes ejecutada desde los archivos; ID final y SHA del tar comprobados. El cargador funciona en flujo para no materializar un tar grande en Windows. La primera exportación y su lectura se conservaron; una extracción inicial de PDF imprimió un carácter no representable en cp1252 y se repitió con UTF-8, conservando los derivados.
- [Guía del clon](LEVANTAR_DESDE_CLON.md), comandos en AGENTS y `scripts/preparar_clon.py`. Verificación de imágenes, SQL, seis discos, monitoreo y k3d; inicio sin reconstruir la API archivada. Los inicios anteriores conservan su opción de reconstrucción. El controlador rechaza bind mounts de otro checkout. El sincronizador integra exportación/comprobación de imágenes; no se cambian WSL, Minikube ni kubeconfig global.
- Docker se inició para revisar los recursos y verificar recuperación. No se ejecutó carga ni Spark ni se escribieron matrículas. Se conservaron respaldos y [estado transaccional de referencia](../evidencias/portabilidad/negocio-origen.json): 3 cursos, 36 alumnos, 36 matrículas, 3 migraciones y 1 reporte.
- [Arranque principal completo](../evidencias/portabilidad/arranque-verificado.json) aprobado: `preparar_clon.py iniciar` terminó con código 0, API/Grafana disponibles y seis objetivos saludables; cinco tablas/cuatro secuencias sin cambios. No se afirma reinstalación completa de Windows/Docker ni prueba en otra PC.
- [Clon local probado](../evidencias/portabilidad/verificacion-clon.json): commit `e5474888ce3478ac5efdf8d5b43f9f80c717c213`, otra carpeta en esta PC, 1671 archivos y sin hardlinks. Preflight desde el clon aprobado. Restauración independiente de SQL con igualdad de cinco tablas/cuatro secuencias (3/36/36/3/1 filas), ocho rutas HTTP y JS/CSS servidos iguales al clon. Copia PostgreSQL/API limitada a 192 MiB cada una, consumo observado de 31.35/50.43 MiB. SQL de copia exportado; contenedores detenidos y volúmenes conservados.
- Desde el clon también se restauraron y verificaron 21 archivos TSDB/WAL/SQLite y [seis imágenes ext4](../evidencias/portabilidad/discos-desde-clon.json) con huellas del gzip/original y `e2fsck` de solo lectura. Se comprobó el rechazo del controlador de cuotas ligado a otro checkout. Se copiaron los doce archivos nuevos/modificados de las pruebas al repositorio, conservando sus bytes; el resultado de discos se guarda con otro nombre para preservar el histórico anterior. No queda una copia única de estas evidencias fuera del repositorio.
- La auditoría comprobó 455 enlaces locales, sintaxis y ausencia de `.gitignore`. Los 111 CSV/SQL ya preparados coinciden byte por byte con el índice. El control de espacios general detectó únicamente finales de SQL de `pg_dump` y espacios de la extracción original del PDF; se conservó su salida y no se alteraron esos originales. Código/documentación superaron su control de formato. Se prepara un último archivo consistente y la subida, con verificación del remoto.
- [Auditoría final](../evidencias/portabilidad/auditoria-final.json) aprobada: 625 binarios/CSV/SQL idénticos al índice, 464 enlaces locales válidos, sintaxis y paquete de imágenes/respaldos comprobados. El último SQL es `inudi-20261208T155036414062Z.sql`, SHA `dffdbd0272b00c1d878f3d532e6d55449ec4509868ba2be5da9b6792fc050c9c`. Negocio/secuencias iguales al corte restaurado desde el clon; solo se hicieron lecturas después del archivo. Monitoreo final: veinte archivos, SHA `5dd22b40ab2fb9ee490bf6e2f0a11ec4dbf99b381b992ee097048e9c584902fa`; el ensayo restauró los 21 del corte anterior y ambos archivos se conservan. Seis discos finales en `datos/respaldos/cuotas/20261208T155034985266Z` con servicios detenidos y discos desmontados.
- Se incluyen todos los archivos físicos, también los PDF recibidos, fragmentos Docker, respaldos originales, copias SQL, logs, perfiles, texto extraído, renderizados y pruebas. El atributo binario de los fragmentos conserva sus bytes y no excluye contenido. La subida se verificará comparando la referencia remota con el commit local; el resultado se comunica después de ejecutarla.
- Hallazgo de recuperación conservado: el primer arranque pasó API/Kubernetes, pero Grafana superó 150 s y el comando terminó con error; luego respondió. Se ajustó únicamente el presupuesto de inicio a 300 s. Prometheus notificó ENOSPC al intentar preasignar su segmento predeterminado de 512 MiB en un ext4 con aproximadamente 487 MiB útiles, pese a ocupar solo 18.9 MiB. Se respaldó monitoreo con servicios detenidos antes de ajustar segmentos a 16 MiB; cuota y datos se conservaron. [Diagnóstico](../evidencias/portabilidad/monitoreo-ajuste/diagnostico.json) y [resultado posterior](../evidencias/portabilidad/monitoreo-ajuste/verificacion-despues.json): una compactación, cero fallos en la instancia reiniciada y sin nuevos ENOSPC. No se rebajaron criterios de carga o recuperación históricos.

## 2026-12-08 - Aclaración: imágenes descargables y conservación íntegra de datos

- Aclaración explícita del usuario durante la subida: «no necesariamente subir las imagenes completas eso si se puede descargar ahi por que son muy pesadas». Se canceló el envío pesado antes de publicar; `origin/main` permanecía en `c4cbe36cb3c7b35e45aaed14fe9e132c7094fbdd`. Esta excepción solo corresponde a capas de contenedores, no a los discos ext4 de datos ni SQL, TSDB/WAL/SQLite, PDF, temporales o evidencias.
- Las exportaciones originales (1 681 268 175 bytes / 30 fragmentos) se conservaron fuera del checkout en `../imagenes-docker-conservadas-20261208`, sin borrar sus archivos. Los dos commits locales anteriores siguen en `codex/archivo-local-imagenes-20261208`, sin publicarse. Se conserva el [inventario original](../evidencias/portabilidad/imagenes-exportadas-manifest.json) y [registro de la decisión](../evidencias/portabilidad/imagenes-descargables-decision.json). No se altera el historial remoto ni se utiliza force push.
- `scripts/imagenes_docker.py` usa ahora un manifiesto ligero: ocho referencias públicas por digest, construcción de API desde su base/paquetes fijados y después controlador de cuotas desde la API. Los Dockerfile, código y dependencias permanecen incluidos. `preparar_clon.py iniciar` integra este proceso antes de restaurar/iniciar; el sincronizador valida referencias/contextos y ya no exporta capas. Se actualizan AGENTS, guía del clon, README, especificaciones, arquitectura, configuración y matriz de requisitos. No hay `.gitignore` ni nuevas exclusiones de Git.
- Consulta real de las ocho referencias públicas y construcción de API/cuotas sin caché aprobadas: [registro](../evidencias/portabilidad/imagenes-descarga-construccion.log). No se borraron las imágenes existentes para simular la prueba. Un primer intento seleccionó por error un alias de archivo como repositorio de descarga; Docker lo rechazó, se preservó [su traza](../evidencias/portabilidad/imagenes-descarga-construccion-intento-1.log) y se corrigió a los repositorios públicos antes de repetir. La validación contrasta digest público y Linux/amd64; no confunde el ID del almacén Docker con una garantía universal entre motores.
- [Arranque con imágenes descargables](../evidencias/portabilidad/arranque-descargable-verificado.json) aprobado: API/PostgreSQL conectados, Grafana sano y seis objetivos activos. Los cinco conjuntos de filas y las cuatro secuencias siguen idénticos a la referencia. Nueva [preparación completa](../evidencias/portabilidad/preparacion-descargable.log) con SQL, monitoreo detenido y seis discos desmontados; se conserva el corte anterior.
- El SQL y todos los respaldos de datos conservados mantienen sus comprobaciones SHA. Las imágenes propias pueden tener otro ID tras construirse; los datos de negocio se recuperan independientemente de sus capas. Se mantiene el requisito de Internet y no se promete equivalencia de CPU/RAM/latencia ni prueba de otra PC física.

- [Clon vigente sin capas Docker](../evidencias/portabilidad/clon-descargable.json) aprobado, commit `2e62c631b5975fee08d3641821df6d4d8057d9ba`: transporte Git con `--no-local --single-branch --branch main`, sin hardlinks ni ramas de archivo pesado. Preflight y preparación de imágenes desde el clon; restauración del SQL más reciente en destino independiente y ocho rutas HTTP correctas. Cinco tablas/cuatro secuencias iguales, 20 archivos TSDB/WAL/SQLite restaurados por SHA. Todos los archivos nuevos generados en el clon se copiaron al repositorio y sus huellas coinciden; contenedores de prueba detenidos y volúmenes conservados. No se repitió Spark ni la carga: la aclaración no los modifica.
- Los seis discos del corte `20261208T161922452868Z` permanecen íntegros en Git y fueron verificados por el preflight del clon. El ensayo anterior de restauración física/fsck de seis discos se conserva, sin presentarlo como un ensayo nuevo del corte posterior. Último SQL `inudi-20261208T161923993925Z.sql`, SHA `361046a542deb13eed60bf267e9919686e27e9d45e2c4b7da3ea222e498cf8c0`; negocio/secuencias intactos y sin escrituras posteriores en la base principal. Último monitoreo completo `20261208T161932604938Z`, SHA `89edc9a7a8ece35f1a059a518b737bd3d89b7c1e51d74bf96d9f6af809ca1a99`, veinte archivos. La prueba vigente recuperó precisamente estos SQL/archivos; las métricas activas posteriores siguen avanzando.
- La publicación usa una nueva línea desde el commit remoto existente, conservando ambos commits no publicados en ramas locales de archivo. No se publica su contenido Docker ni se modifica el historial remoto. Se fuerza la inclusión de todos los archivos del checkout y se audita antes de publicar; la subida se dará por terminada solo después de comparar SHA local/remoto. Auditoría del paquete vigente en [resultado](../evidencias/portabilidad/auditoria-descargable.json).

## Plantilla para nuevas sesiones

```text
Fecha y zona:
Objetivo de la sesión:
Equipo o entorno (sin credenciales):
Cambios y archivos:
Decisiones registradas:
Datos modificados y respaldo asociado:
Comandos y verificaciones:
Evidencias y resultados reales:
Estado de sincronización:
Pendientes:
```

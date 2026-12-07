# Registro de configuración

Estado: API 0.4.0 con pantallas, recursos/recuperación y Kubernetes local verificados el 2026-12-07. Todo se ejecuta en esta PC, sin aprovisionamiento cloud. Ver [Kubernetes local](KUBERNETES_LOCAL.md).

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
| Datasets y resultados | `datos/datasets/`. |
| Respaldos portables | `datos/respaldos/`. |
| Logs | `datos/logs/api.jsonl`; no se incluyen las sondas periódicas `/health` y `/ready` como actividad académica. |
| Temporales | `tmp/`; se conservan y se versionan. |

## Tecnologías y estado

| Capa | Propuesta | Falta definir |
| --- | --- | --- |
| Interfaz | HTML/CSS/JavaScript en `sistema/api/app/static/` | Implementada; servida por FastAPI, sin nuevas dependencias ni recursos externos. Reportes pendientes. |
| API | FastAPI 0.165.1, Uvicorn 0.55.0, Python 3.11.18 en contenedor | API 0.4.0: mismas funciones, encabezado `X-INUDI-Instancia` y logs por réplica; reportes pendientes. |
| Base de datos | PostgreSQL 16.16, cliente psycopg 3.3.9 | Cursos, alumnos y matrículas; respaldo/restauración y secuencias verificados. |
| Validación de correo | email-validator 2.4.0 y dnspython 2.9.2 | Utilizados por EmailStr; no hay envío de correos ni integración con cuentas reales. |
| Contenedores | Docker Engine 29.8.0 y Compose 5.5.1 en esta PC | API y PostgreSQL locales; posteriores servicios todavía pendientes. |
| Orquestación | K3s 1.37.3+k3s1 / k3d 5.9.0 | Un nodo 2 CPU/2.5 GiB, dos API de 192 MiB, proxy 64 MiB; balanceo, aislamiento, sustitución y reinicio comprobados. |
| Procesamiento | Spark/PySpark locales, Master + 2 Workers | Versión, cuotas, particiones y entradas/salidas compartidas. |
| Métricas | Prometheus y exportadores locales | Versiones, objetivos, consultas y retención. |
| Dashboards | Grafana local | Versión, fuente de datos, paneles y acceso. |
| Despliegue externo | Fuera del alcance vigente | No crear cuentas/créditos, hosting ni recursos cloud. |
| Aprovisionamiento | Compose y futuros YAML de Kubernetes local | Archivos declarativos versionados; no aprovisionamiento en un proveedor. |

## Entorno local ejecutable

- Archivo: `config/local.env`, con credenciales ficticias de desarrollo versionadas.
- Proyecto Compose: `inudi-local`.
- Entrada: `http://127.0.0.1:8010`; el puerto 8000 estaba ocupado por otro proceso y se conservó.
- Pantallas: `/` con vistas `#cursos`, `#alumnos`, `#matriculas`; recursos locales: `/assets/`; resumen JSON: `/api/v1`. Documentación: `/docs`; salud: `/health`; disponibilidad del esquema: `/ready`; rutas de negocio: `/api/v1/cursos`, `/api/v1/alumnos`, `/api/v1/matriculas`. Ver [API local](API_LOCAL.md) y [Pantallas locales](INTERFAZ_LOCAL.md).
- Base: `inudi_matriculas`; usuario local de prueba: `inudi_local`. La contraseña ficticia está en `config/local.env`.
- PostgreSQL escucha solo en la red interna Docker, sin publicar 5432 al host.
- Redes Compose: `entrada` y `datos`; `datos` tiene `internal: true`. Es aislamiento local, no una VPC de proveedor. La diferencia con la guía se registra en la matriz de requisitos.
- Cuotas locales: API 0.5 CPU y 256 MiB; PostgreSQL 1 CPU y 512 MiB. Cuotas de almacenamiento/red y escalado se desarrollarán en etapas posteriores.
- Volumen: `inudi-local-postgres`; inicialización nueva: `infraestructura/local/postgres/001_catalogo.sql`. Actualización sin reiniciar datos: `infraestructura/local/postgres/migraciones/002_alumnos_matriculas.sql`.
- Imagen API: `inudi-matriculas-api:0.4.0`. Bases Python/PostgreSQL fijadas por digest; K3s y herramienta en `config/kubernetes/local.json`. Referencias históricas conservadas y estado actual en `evidencias/kubernetes/`.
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
- Modos Compose, ensayo y reposo del paso 4 en [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md). Kubernetes ya tiene un perfil probado; Spark/monitoreo y la pila conjunta siguen pendientes de dimensionamiento.

## Kubernetes activo desde el paso 5

- Nombre `inudi`; nodo `k3d-inudi-server-0`, proxy `k3d-inudi-serverlb`, namespace `inudi`. Sin nodos agentes. k3d/CLI y manifiestos están versionados; kubectl se ejecuta dentro del nodo, sin modificar el contexto global ni Minikube.
- Entrada localhost:8010 al NodePort 30080 y API Kubernetes localhost:6550. PostgreSQL conserva Compose y su volumen; API Compose detenida mientras el clúster atiende.
- Cada API: requests 100m/96 MiB, limits 400m/192 MiB, raíz de solo lectura, usuario 1000 y sin token de ServiceAccount. Startup `/health`, readiness `/ready`, liveness `/health`; preStop 3 s y terminación 15 s.
- ResourceQuota y NetworkPolicy en `infraestructura/kubernetes/aplicacion.yaml`; Secret ficticio, EndpointSlice y permiso de PostgreSQL se recalculan en `config/kubernetes/conexion-generada.json`.
- Logs por pod en `datos/logs/kubernetes/`, montados en `/var/inudi/logs` del nodo. No hay cuota de espacio del hostPath, IOPS o tasa de red, ni límite de PIDs por pod configurado.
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

- Tablas de negocio: `cursos`, `alumnos` y `matriculas`.
- `alumnos_email_unico`: unicidad del correo normalizado. Check adicional exige minúsculas y ausencia de espacios exteriores.
- `matriculas_alumno_curso_unico`: unicidad del par alumno/curso. Claves foráneas impiden referencias huérfanas.
- Fechas de registro/matrícula: `timestamptz`; JSON y filtros diarios en UTC. Estado de matrícula: `ACTIVA`.
- Las consultas de alumnos/matrículas tienen límite de 50 por defecto y máximo 100.
- `scripts/migrar_base_datos.py` registra archivo y SHA-256 en `esquema_migraciones`. Hace respaldo antes de cambios y aplica SQL bajo transacción y bloqueo asesor.
- Una migración aplicada no se edita: los cambios se escriben como un nuevo SQL numerado. La repetición con el mismo checksum no vuelve a crear tablas ni reinicia datos.
- Verificación manual con PostgreSQL iniciado: `python -B scripts/migrar_base_datos.py`.
- `/ready` comprueba que las tablas de alumnos y matrículas estén disponibles, además de conectar.

El verificador de etapa 2 crea/conserva datos ficticios y guarda cada ejecución en JSON. Se probaron duplicados con ocho solicitudes simultáneas, rechazos SQL directos, idempotencia de la migración y restauración de datos/secuencias. No se ejecuta una limpieza posterior.

## Incidencia registrada

FastAPI 0.165.1 con OpenTelemetry API 1.46.0 produjo inicialmente HTTP 500 en su telemetría nativa por una firma incompatible de `get_logger`. En esta etapa se desactivó esa telemetría mediante `telemetry={"tracing": false, "metrics": false, "logs": false}`. Los logs propios de la aplicación siguen activos; Prometheus/Grafana todavía no están implementados. Se conserva el error en `evidencias/local/incidencia-fastapi-telemetria.txt`.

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

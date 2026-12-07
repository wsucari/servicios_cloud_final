# Registro de configuración

Estado: etapa 3 local implementada con pantallas de cursos, alumnos y matrículas sin duplicados. Decisión del 2026-12-07: todos los servicios se ejecutarán en esta única PC, sin aprovisionamiento cloud. Ver [Tecnología y lineamientos](TECNOLOGIA_Y_LINEAMIENTOS.md).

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
| API | FastAPI 0.165.1, Uvicorn 0.55.0, Python 3.11.18 en contenedor | API 0.3.0: pantallas, salud, catálogo, alumnos y matrículas implementados; reportes pendientes. |
| Base de datos | PostgreSQL 16.16, cliente psycopg 3.3.9 | Cursos, alumnos y matrículas; respaldo/restauración y secuencias verificados. |
| Validación de correo | email-validator 2.4.0 y dnspython 2.9.2 | Utilizados por EmailStr; no hay envío de correos ni integración con cuentas reales. |
| Contenedores | Docker Engine 29.8.0 y Compose 5.5.1 en esta PC | API y PostgreSQL locales; posteriores servicios todavía pendientes. |
| Orquestación | Kubernetes local | Distribución, nodos, manifiestos y almacenamiento según capacidad medida. |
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
- Imagen API: `inudi-matriculas-api:0.3.0`. Bases Python y PostgreSQL fijadas por digest en Dockerfile/Compose. Se conservan referencias históricas y las de la API actual en `evidencias/local/`.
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

`iniciar-local.ps1` espera healthchecks, conserva el volumen existente y restaura el respaldo cuando no hay volumen. Después ejecuta las migraciones y actualiza la API. La restauración aplica SQL en una transacción y verifica SHA-256. La prueba automatizada utiliza otra base local de esta PC; queda pendiente comprobar la recreación completa en un entorno local independiente sin alterar el volumen de trabajo.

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

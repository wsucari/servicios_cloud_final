# Registro de configuración

Estado: etapa 1 local implementada con API y catálogo persistente. No hay infraestructura cloud creada. La elección tecnológica se explica en [Tecnología y lineamientos](TECNOLOGIA_Y_LINEAMIENTOS.md).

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
| Interfaz | HTML/CSS/JavaScript, propuesta para la siguiente etapa | Todavía no implementada. |
| API | FastAPI 0.165.1, Uvicorn 0.55.0, Python 3.11.18 en contenedor | Implementados salud, disponibilidad y catálogo; faltan alumnos, matrículas y reportes. |
| Base de datos | PostgreSQL 16.16, cliente psycopg 3.3.9 | Catálogo implementado, respaldo y restauración verificados; faltan entidades de alumnos/matrículas. |
| Contenedores | Docker Engine 29.8.0 y Compose 5.5.1 en esta PC | API y PostgreSQL locales; posteriores servicios todavía pendientes. |
| Orquestación | Kubernetes | Distribución, nodos, manifiestos y almacenamiento. |
| Procesamiento | Spark y PySpark, ruta Master + 2 Workers | Versión, cuotas, particiones, entrada/salida y modo de ejecución. |
| Métricas | Prometheus y exportadores | Versiones, objetivos, consultas y retención. |
| Dashboards | Grafana | Versión, fuente de datos, paneles y acceso. |
| Nube | Sin elegir | Cuenta, elegibilidad de créditos, región, cuotas, costos y red. |
| Aprovisionamiento | Archivos declarativos versionados | Evaluar Terraform u otra herramienta; Terraform no es obligación explícita de la guía. |

## Entorno local ejecutable

- Archivo: `config/local.env`, con credenciales ficticias de desarrollo versionadas.
- Proyecto Compose: `inudi-local`.
- Entrada: `http://127.0.0.1:8010`; el puerto 8000 estaba ocupado por otro proceso y se conservó.
- Documentación: `/docs`; salud: `/health`; conexión PostgreSQL: `/ready`; catálogo: `/api/v1/cursos`.
- Base: `inudi_matriculas`; usuario local de prueba: `inudi_local`. La contraseña ficticia está en `config/local.env`.
- PostgreSQL escucha solo en la red interna Docker, sin publicar 5432 al host.
- Redes Compose: `entrada` y `datos`; `datos` tiene `internal: true`. Esto no sustituye todavía la VPC/subredes del despliegue cloud.
- Cuotas locales: API 0.5 CPU y 256 MiB; PostgreSQL 1 CPU y 512 MiB. Cuotas de almacenamiento/red y escalado se desarrollarán en etapas posteriores.
- Volumen: `inudi-local-postgres`; inicialización nueva: `infraestructura/local/postgres/001_catalogo.sql`.
- Imagen API: `inudi-matriculas-api:0.1.0`. Bases Python y PostgreSQL fijadas por digest en Dockerfile/Compose; referencias registradas en `evidencias/local/imagenes-base.json`.
- Dependencias directas: `sistema/api/requirements.txt`; dependencias resueltas: `requirements.lock.txt`, aplicado como restricciones durante la construcción.
- Python en el host de esta PC: 3.11.9, utilizado solo para los scripts. Los scripts requieren Python 3.11 o posterior.

Desde la raíz:

```powershell
.\scripts\iniciar-local.ps1
python -B scripts/verificar_local.py
python -B scripts/base_datos.py respaldar
.\scripts\detener-local.ps1
```

`iniciar-local.ps1` espera healthchecks, conserva un volumen existente y restaura el respaldo versionado cuando el volumen aún no existe. La restauración aplica el SQL en una transacción y comprueba su SHA-256. La prueba automatizada utiliza otra base local; el ensayo en la laptop sigue pendiente.

## Incidencia registrada

FastAPI 0.165.1 con OpenTelemetry API 1.46.0 produjo inicialmente HTTP 500 en su telemetría nativa por una firma incompatible de `get_logger`. En esta etapa se desactivó esa telemetría mediante `telemetry={"tracing": false, "metrics": false, "logs": false}`. Los logs propios de la aplicación siguen activos; Prometheus/Grafana todavía no están implementados. Se conserva el error en `evidencias/local/incidencia-fastapi-telemetria.txt`.

## Parámetros que deben anotarse al implementar

- Versiones exactas de runtimes, dependencias, imágenes y herramientas.
- Comandos para instalar, construir, iniciar, detener y verificar cada componente.
- Puertos internos, entradas públicas, rutas, DNS y reglas de acceso.
- Cuotas y reservas de CPU, RAM, almacenamiento y red; mecanismo usado para aplicarlas.
- Ubicación lógica de los datos, volúmenes, objetos y resultados.
- Cadena de conexión de desarrollo portable, con credenciales de prueba cuando corresponda.
- Semilla, cantidad de registros, esquema y versión del dataset.
- Réplicas mínimas/máximas, métricas, umbrales y tiempos de escalado.
- Frecuencia y retención de métricas y procedimiento de acceso a interfaces de monitoreo.
- Fallo ensayado, objetivo de recuperación y recursos necesarios.
- Crédito disponible, vigencia, servicios elegibles y consumo comprobado. No suponer que una cuenta dispone de una oferta hasta verificarla.
- Cómo exportar, identificar, restaurar y validar la base de datos antes de cambiar de equipo.

## Reglas de portabilidad

Las configuraciones de desarrollo necesarias se guardarán en `config/` o en el componente correspondiente y se versionarán. Usar rutas relativas y variables de entorno. No depender de una unidad, un nombre de usuario o una carpeta particular de la PC.

Las credenciales reales de nube se obtendrán de mecanismos de autenticación del equipo autorizado. Documentar sus nombres y procedimiento de acceso, sin registrar el valor secreto en la documentación.

Los cambios de configuración deben enlazarse desde [Bitácora](BITACORA.md) y, si cambian una decisión de diseño, desde [Decisiones](DECISIONES.md).

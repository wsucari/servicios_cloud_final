# Proyecto final de Servicios Cloud: INUDI Perú

Repositorio único para desarrollar y ejecutar todo el proyecto en esta PC. Aquí se conservarán el material del curso, las indicaciones, la documentación, el sistema, la infraestructura, los datos, los respaldos, las evidencias y los temporales.

## Qué vamos a desarrollar

La propuesta de trabajo es un **prototipo de matrículas y análisis de actividad de una plataforma de cursos inspirada en INUDI Perú**. Permitirá consultar cursos, registrar y consultar matrículas y obtener reportes mediante procesamiento distribuido.

El escenario académico simula alta demanda y fallos de servicios. No se afirma que la plataforma real de INUDI tenga esos problemas. Se utilizarán datos de prueba y un entorno independiente de producción.

**Decisión vigente del 2026-12-07: toda la ejecución será local en esta única PC.** Interfaz, API, base de datos, Kubernetes, Spark y monitoreo se desarrollarán aquí, sin hosting ni servicios cloud contratados. GitHub se mantiene para versionar y conservar todos los archivos.

Se trabajarán redes/almacenamiento, contenedores/orquestación, procesamiento distribuido, monitoreo y resiliencia en un laboratorio local. El diseño físico y la comparación económica frente a nube serán documentales. La guía original pide despliegue híbrido/cloud: esta diferencia queda registrada, sin suponer aceptación del docente.

## Estado actual

- **Clonar y levantar con los datos:** [guía completa](docs/LEVANTAR_DESDE_CLON.md). Con Python y Docker Desktop Linux preparados: `python -B scripts/preparar_clon.py iniciar`. Descarga ocho imágenes públicas y construye API/cuotas desde el código. SQL, discos y monitoreo se incluyen completos; necesita Internet en el primer inicio.
- **PDF entregados:** [Informe - Proyecto Final](<entregables/informe/Informe - Proyecto Final.pdf>) (48 páginas) y [Diapositivas - Proyecto Final](<entregables/presentacion/Diapositivas - Proyecto Final.pdf>) (10 páginas). Se conservan los archivos proporcionados por el usuario.

- Material del curso revisado: 24 PDF en `material-avanzado-durante-el-curso/`.
- Guía principal: [Proyecto_Final_Indicaciones.pdf](Proyecto_Final_Indicaciones.pdf).
- Git y remoto existentes conservados: <https://github.com/wsucari/servicios_cloud_final>.
- **Sistema implementado:** cursos, alumnos, matrículas y reportes sobre FastAPI/PostgreSQL; API con dos réplicas Kubernetes.
- **Abrir el sistema:** <http://127.0.0.1:8010/>. Contrato técnico interno en [API](docs/API_LOCAL.md); no se publican Swagger ni metadatos editoriales.
- Respaldos SQL, logs y recuperación verificada en contenedores y volumen nuevos de esta PC; archivos del ensayo conservados dentro del repositorio.
- Los correos de alumnos son únicos y se normalizan; una matrícula alumno/curso no se duplica, incluso con solicitudes concurrentes.
- Pantallas con búsqueda, registro, filtros, paginación, avisos de duplicados y fechas en Lima. Ver [uso y pruebas de la interfaz](docs/INTERFAZ_LOCAL.md).
- **Paso 4 completado:** recursos medidos, aislamiento de red comprobado y recuperación local independiente verificada. Ver [recursos y recuperación](docs/RECURSOS_Y_RECUPERACION_LOCAL.md).
- **Paso 5 completado:** Kubernetes local con dos réplicas, balanceo, políticas de red, sondas y sustitución automática de pod verificados. Ver [Kubernetes local](docs/KUBERNETES_LOCAL.md).
- **Paso 6 completado:** Spark con Master/dos Workers, referencias contrastadas, DAG/caché y reportes consultables. Ver [analítica y pruebas](docs/ANALITICA_Y_REPORTES.md).
- **Paso 7 probado y revisado visualmente:** Prometheus/Grafana, seis objetivos, diez paneles e historial restaurado. [Abrir seguimiento](http://127.0.0.1:3010/d/inudi-servicios/inudi?kiosk).
- **Paso 8 probado:** 2700 lecturas sin errores, escalado 2→3→2 y recuperación de pod en 16.668 s. [Pruebas, capturas y figuras](docs/PRUEBAS_CARGA_Y_RECUPERACION.md).
- **Paso 9 documentado:** [diseño físico](docs/DISENO_DATA_CENTER.md) y [comparación con nube](docs/COMPARACION_TECNICA_Y_ECONOMICA.md), con cálculos, precios y figuras.
- **Paso 10:** redacción del informe entregada por chat y [presentación Canva de diez diapositivas preparada](docs/PRESENTACION_CANVA.md), con ocho imágenes originales y copia PDF. El usuario incorporó el informe PDF de 48 páginas; ver su revisión interna. [Cuotas](docs/CUOTAS_DISCO_Y_RED.md) y [capturas Grafana/Spark UI](evidencias/capturas/README.md) verificadas. La autenticación queda fuera del alcance mínimo actual.
- Medición: 7.83 GiB RAM física y 3.74 GiB visibles en Docker; memoria libre de Windows ajustada. Aplicación más monitoreo medidos en unos 902 MiB entre contenedores; Spark funciona por turnos, con aplicación y seguimiento pausados. No se probó la pila simultánea completa ni capacidad máxima. No se planifica un segundo equipo ni despliegue externo.

## Por dónde empezar

| Documento | Contenido |
| --- | --- |
| [Tecnología y lineamientos](docs/TECNOLOGIA_Y_LINEAMIENTOS.md) | Qué impone la guía y qué tecnologías elegimos para empezar. |
| [API local](docs/API_LOCAL.md) | Cómo registrar alumnos y matrículas y cómo se evitan los duplicados. |
| [Pantallas locales](docs/INTERFAZ_LOCAL.md) | Uso de cursos, alumnos y matrículas, capturas y pruebas. |
| [Recursos y recuperación](docs/RECURSOS_Y_RECUPERACION_LOCAL.md) | Capacidad medida, red, cuotas y ensayo con volumen independiente. |
| [Carga y recuperación](docs/PRUEBAS_CARGA_Y_RECUPERACION.md) | Protocolo, política, resultados, recursos, SQL y capturas para el informe. |
| [Diseño del data center](docs/DISENO_DATA_CENTER.md) | Carga, capacidad, red, UPS, climatización y redundancia propuestas. |
| [Comparación física/cloud](docs/COMPARACION_TECNICA_Y_ECONOMICA.md) | TCO 36 meses, supuestos, fuentes y sensibilidad; sin desplegar nube. |
| [Monitoreo](docs/MONITOREO_LOCAL.md) | Métricas, recursos medidos, paneles y recuperación. |
| [Analítica y reportes](docs/ANALITICA_Y_REPORTES.md) | Datos, procesamiento distribuido, resultados, recursos y operación por turnos. |
| [Presentación](docs/NORMAS_PRESENTACION.md) | Regla interna: textos de dominio en sistema y entregables, sin notas de preparación. |
| [Kubernetes local](docs/KUBERNETES_LOCAL.md) | Operación del clúster, recursos, réplicas, pruebas y límites. |
| [Especificaciones](docs/ESPECIFICACIONES.md) | Caso empresarial, alcance, funciones y datos del prototipo. |
| [Requisitos y rúbrica](docs/REQUISITOS_Y_RUBRICA.md) | Obligaciones de la guía, puntajes y evidencias necesarias. |
| [Arquitectura](docs/ARQUITECTURA.md) | Componentes propuestos y relaciones entre ellos. |
| [Plan de trabajo](docs/PLAN_DE_TRABAJO.md) | Etapas y pendientes de implementación. |
| [Índice del informe](docs/INDICE_INFORME.md) | Estructura del documento final. |
| [Configuración](docs/CONFIGURACION.md) | Tecnologías, parámetros y decisiones todavía pendientes. |
| [Decisiones](docs/DECISIONES.md) | Qué se decidió, por qué y con qué estado. |
| [Bitácora](docs/BITACORA.md) | Registro cronológico de avances y verificaciones. |
| [Sincronización](docs/SINCRONIZACION.md) | Versionado completo, subida a GitHub y recuperación local de datos. |
| [Instrucciones del proyecto](AGENTS.md) | Reglas permanentes para asistentes y colaboradores. |

## Iniciar el sistema local

Requisitos del equipo: Git, Docker Desktop con motor Linux iniciado y Python 3.11 o posterior. El binario k3d verificado está incluido en el repositorio. Modo actual: API/interfaz en Kubernetes y el mismo PostgreSQL de Compose.

```powershell
python -B scripts/kubernetes_local.py iniciar
```

Se conserva la base y se pausa la API Compose para compartir la entrada localhost:8010. Para preparar una copia nueva sin volumen, ejecutar primero `scripts/iniciar-local.ps1`, que restaura el SQL versionado, y después iniciar Kubernetes. Para volver a Compose: `python -B scripts/kubernetes_local.py detener` seguido de `scripts/iniciar-local.ps1`.

Para comprobar la etapa:

```powershell
python -B scripts/verificar_matriculas.py
python -B scripts/verificar_kubernetes_local.py
```

El verificador crea y conserva alumnos y matrículas ficticios de prueba; genera evidencia de concurrencia y respaldo/restauración. El verificador de etapa 1 se conserva como comprobación histórica del catálogo.

Para detenerla conservando un respaldo:

```powershell
.\scripts\detener-local.ps1
```

Más detalles en [el sistema](sistema/README.md) y [Configuración](docs/CONFIGURACION.md).

## Ruta de trabajo actual

Pasos 0 a 8 probados en su alcance; diseño/comparación documentados y panel revisado visualmente. Presentación preparada e informe PDF incorporado y revisado. Spark se ejecuta por turnos con la aplicación pausada. Detalle en el [plan completo](docs/PLAN_DE_TRABAJO.md).

## Organización

```text
proyecto-final/
  Proyecto_Final_Indicaciones.pdf
  material-avanzado-durante-el-curso/  PDF originales
  docs/                              especificaciones y anotaciones
  sistema/                           API local e interfaz HTML/CSS/JavaScript
  infraestructura/                   Docker, Kubernetes, Spark y monitoreo
  config/                            configuración portable de desarrollo
  datos/
    datasets/                        datos de pruebas funcionales
    analitica/                       cortes CSV, resultados Spark, eventos y DAG
    respaldos/                       exportaciones SQL y manifest del último respaldo
    logs/                            actividad JSONL de la API
  evidencias/                        capturas, comandos y mediciones reales
  entregables/
    informe/                         versiones del informe
    presentacion/                    diapositivas y guion
  scripts/                           herramientas de sincronización
  tmp/                               temporales conservados y versionados
```

## Regla de versionado

**Se incluye todo el contenido del proyecto**, también PDF, archivos ocultos de trabajo, temporales, configuraciones locales portables, datasets, respaldos y binarios. **No se utiliza ni se debe crear un archivo `.gitignore`.** La carpeta interna `.git` es la única excepción inherente a Git.

Git no conserva carpetas vacías: se agregan archivos `.gitkeep` donde hagan falta. La base de datos se exporta a `datos/respaldos/` mediante `scripts/base_datos.py`; los logs se escriben directamente en `datos/logs/`. Se conservan todas las exportaciones generadas.

No se borrarán temporales ni se excluirán archivos para simplificar una entrega. Si el alojamiento Git impide subir un archivo, se resolverá su almacenamiento, por ejemplo con Git LFS, sin dejarlo únicamente en un equipo.

## Versionado y cierre de sesión

Antes de comenzar una sesión:

```powershell
git pull --ff-only
```

Al terminar, desde la raíz:

```powershell
.\scripts\sincronizar.ps1 -Mensaje 'Describe el avance de esta sesión'
```

Cuando existe el manifest `datos/respaldos/ultimo.json`, el script actualiza primero el respaldo PostgreSQL. Después incluye todos los archivos con `git add -f -A`, audita que no quede ningún archivo local fuera del índice, crea el commit cuando corresponde y lo sube a `origin`. Si no puede respaldar, se detiene antes de subir.

La subida a GitHub conserva archivos e historial; los servicios se inician en esta PC con los scripts locales. Para detalles y recuperación de datos, consultar [Sincronización](docs/SINCRONIZACION.md).

## Entregables académicos

1. Informe técnico PDF o DOCX con arquitectura, dimensionamiento, comparación económica y pruebas.
2. Repositorio Git o archivo comprimido con código, configuraciones y dataset.
3. Presentación de máximo 10 diapositivas, demostración en vivo con fallo controlado y preguntas individuales.

El proyecto representa el 40 % del promedio final. La guía original permanece íntegra para consulta.

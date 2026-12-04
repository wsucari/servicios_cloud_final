# Proyecto final de Servicios Cloud: INUDI Perú

Repositorio único para trabajar en la PC y la laptop. Aquí se conservarán el material del curso, las indicaciones, la documentación, el futuro sistema, la infraestructura, los datos, los respaldos, las evidencias y los temporales.

## Qué vamos a desarrollar

La propuesta de trabajo es un **prototipo de matrículas y análisis de actividad de una plataforma de cursos inspirada en INUDI Perú**. Permitirá consultar cursos, registrar y consultar matrículas y obtener reportes mediante procesamiento distribuido.

El escenario académico simula alta demanda y fallos de servicios. No se afirma que la plataforma real de INUDI tenga esos problemas. Se utilizarán datos de prueba y un entorno independiente de producción.

La aplicación estará acompañada por los cinco módulos de la guía: redes y almacenamiento; contenedores y orquestación; procesamiento distribuido; monitoreo, escalabilidad y resiliencia; y diseño de un data center físico con comparación económica frente a la nube.

## Estado actual

- Material del curso revisado: 24 PDF en `material-avanzado-durante-el-curso/`.
- Guía principal: [Proyecto_Final_Indicaciones.pdf](Proyecto_Final_Indicaciones.pdf).
- Git y remoto existentes conservados: <https://github.com/wsucari/servicios_cloud_final>.
- **Etapa 2 local implementada:** catálogo de cursos, alumnos y registro/consulta de matrículas mediante FastAPI y PostgreSQL en Docker Compose.
- Documentación local de la API: <http://127.0.0.1:8010/docs>. Catálogo: <http://127.0.0.1:8010/api/v1/cursos>.
- Respaldos SQL, restauración a otra base y logs locales guardados dentro del repositorio.
- Los correos de alumnos son únicos y se normalizan; una matrícula alumno/curso no se duplica, incluso con solicitudes concurrentes.
- La interfaz web del sistema y la autenticación siguen pendientes. Tampoco hay Kubernetes, Spark, monitoreo ni despliegue cloud implementados.
- El proveedor de nube, los créditos disponibles, el presupuesto y el dimensionamiento están pendientes de validar.

## Por dónde empezar

| Documento | Contenido |
| --- | --- |
| [Tecnología y lineamientos](docs/TECNOLOGIA_Y_LINEAMIENTOS.md) | Qué impone la guía y qué tecnologías elegimos para empezar. |
| [API local](docs/API_LOCAL.md) | Cómo registrar alumnos y matrículas y cómo se evitan los duplicados. |
| [Especificaciones](docs/ESPECIFICACIONES.md) | Caso empresarial, alcance, funciones y datos del prototipo. |
| [Requisitos y rúbrica](docs/REQUISITOS_Y_RUBRICA.md) | Obligaciones de la guía, puntajes y evidencias necesarias. |
| [Arquitectura](docs/ARQUITECTURA.md) | Componentes propuestos y relaciones entre ellos. |
| [Plan de trabajo](docs/PLAN_DE_TRABAJO.md) | Etapas y pendientes de implementación. |
| [Índice del informe](docs/INDICE_INFORME.md) | Estructura del documento final. |
| [Configuración](docs/CONFIGURACION.md) | Tecnologías, parámetros y decisiones todavía pendientes. |
| [Decisiones](docs/DECISIONES.md) | Qué se decidió, por qué y con qué estado. |
| [Bitácora](docs/BITACORA.md) | Registro cronológico de avances y verificaciones. |
| [Sincronización](docs/SINCRONIZACION.md) | Cómo pasar todo el trabajo entre equipos mediante Git. |
| [Instrucciones del proyecto](AGENTS.md) | Reglas permanentes para asistentes y colaboradores. |

## Iniciar el sistema local

Requisitos del equipo: Git, Docker Desktop con motor Linux iniciado y Python 3.11 o posterior para los scripts de respaldo. La API y PostgreSQL se ejecutan en contenedores.

```powershell
.\scripts\iniciar-local.ps1
```

En una copia nueva sin el volumen local, el script restaura el último respaldo versionado. Si ya existe el volumen, conserva sus datos. Después aplica migraciones pendientes sin reinicializar el catálogo y actualiza la API.

Para comprobar la etapa:

```powershell
python -B scripts/verificar_matriculas.py
```

El verificador crea y conserva alumnos y matrículas ficticios de prueba; genera evidencia de concurrencia y respaldo/restauración. El verificador de etapa 1 se conserva como comprobación histórica del catálogo.

Para detenerla conservando un respaldo:

```powershell
.\scripts\detener-local.ps1
```

Más detalles en [el sistema](sistema/README.md) y [Configuración](docs/CONFIGURACION.md).

## Organización

```text
proyecto-final/
  Proyecto_Final_Indicaciones.pdf
  material-avanzado-durante-el-curso/  PDF originales
  docs/                              especificaciones y anotaciones
  sistema/                           API local y futura interfaz
  infraestructura/                   Docker, Kubernetes, Spark y monitoreo
  config/                            configuración portable de desarrollo
  datos/
    datasets/                        datos de prueba y resultados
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

## Trabajo entre equipos

Antes de comenzar una sesión:

```powershell
git pull --ff-only
```

Al terminar, desde la raíz:

```powershell
.\scripts\sincronizar.ps1 -Mensaje 'Describe el avance de esta sesión'
```

Cuando existe el manifest `datos/respaldos/ultimo.json`, el script actualiza primero el respaldo PostgreSQL. Después incluye todos los archivos con `git add -f -A`, audita que no quede ningún archivo local fuera del índice, crea el commit cuando corresponde y lo sube a `origin`. Si no puede respaldar, se detiene antes de subir.

La sincronización de archivos no instala dependencias ni inicia servicios en el otro equipo. Esos pasos deberán quedar documentados cuando se construya la aplicación. Para detalles y recuperación de datos, consultar [Sincronización](docs/SINCRONIZACION.md).

## Entregables académicos

1. Informe técnico PDF o DOCX con arquitectura, dimensionamiento, comparación económica y pruebas.
2. Repositorio Git o archivo comprimido con código, configuraciones y dataset.
3. Presentación de máximo 10 diapositivas, demostración en vivo con fallo controlado y preguntas individuales.

La guía establece equipos de 3 a 4 integrantes y entrega antes de la sesión 35 de la semana 18. No fija una fecha calendario. El proyecto representa el 40 % del promedio final.

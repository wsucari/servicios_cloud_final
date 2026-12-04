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
- Esta etapa prepara la documentación y la sincronización.
- **Todavía no hay aplicación, base de datos, clúster ni despliegue implementados.**
- El proveedor de nube, los créditos disponibles, el presupuesto y el dimensionamiento están pendientes de validar.

## Por dónde empezar

| Documento | Contenido |
| --- | --- |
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

## Organización

```text
proyecto-final/
  Proyecto_Final_Indicaciones.pdf
  material-avanzado-durante-el-curso/  PDF originales
  docs/                              especificaciones y anotaciones
  sistema/                           futura aplicación
  infraestructura/                   Docker, Kubernetes, Spark y monitoreo
  config/                            configuración portable de desarrollo
  datos/
    datasets/                        datos de prueba y resultados
    respaldos/                       futuras exportaciones de base de datos
  evidencias/                        capturas, comandos y mediciones reales
  entregables/
    informe/                         versiones del informe
    presentacion/                    diapositivas y guion
  scripts/                           herramientas de sincronización
  tmp/                               temporales conservados y versionados
```

## Regla de versionado

**Se incluye todo el contenido del proyecto**, también PDF, archivos ocultos de trabajo, temporales, configuraciones locales portables, datasets, respaldos y binarios. **No se utiliza ni se debe crear un archivo `.gitignore`.** La carpeta interna `.git` es la única excepción inherente a Git.

Git no conserva carpetas vacías: se agregan archivos `.gitkeep` donde hagan falta. Instalar programas, ejecutar contenedores o copiar una carpeta no exporta automáticamente una base de datos: su futura implementación deberá incluir respaldo y restauración reproducibles dentro del repositorio.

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

El script incluye todos los archivos con `git add -f -A`, audita que no quede ningún archivo local fuera del índice, crea el commit cuando corresponde y lo sube a `origin`. No exporta una base de datos: esa integración sigue pendiente porque todavía no existe el sistema.

La sincronización de archivos no instala dependencias ni inicia servicios en el otro equipo. Esos pasos deberán quedar documentados cuando se construya la aplicación. Para detalles y recuperación de datos, consultar [Sincronización](docs/SINCRONIZACION.md).

## Entregables académicos

1. Informe técnico PDF o DOCX con arquitectura, dimensionamiento, comparación económica y pruebas.
2. Repositorio Git o archivo comprimido con código, configuraciones y dataset.
3. Presentación de máximo 10 diapositivas, demostración en vivo con fallo controlado y preguntas individuales.

La guía establece equipos de 3 a 4 integrantes y entrega antes de la sesión 35 de la semana 18. No fija una fecha calendario. El proyecto representa el 40 % del promedio final.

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

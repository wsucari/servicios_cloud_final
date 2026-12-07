# Pantallas locales de INUDI

Etapa 3 implementada y comprobada el 2026-12-07, America/Lima. Abrir <http://127.0.0.1:8010/> con Docker Desktop y los servicios locales iniciados. Todo se ejecuta en esta PC, con datos ficticios y sin autenticación.

## Uso

1. **Cursos:** consultar el catálogo, buscar por nombre/código y pulsar `Matricular alumno` para abrir el formulario con ese curso seleccionado. El catálogo se consulta; todavía no hay creación o edición de cursos.
2. **Alumnos:** pulsar `Nuevo alumno`, completar nombres, apellidos y correo ficticios y guardar. Buscar por nombre/correo. Desde una fila se puede matricular al alumno o consultar sus matrículas.
3. **Matrículas:** pulsar `Nueva matrícula`, buscar y seleccionar un alumno, escoger curso y registrar. Si ya existe el par alumno/curso, se muestra el aviso y el formulario permanece abierto. El correo repetido también se rechaza.
4. **Reportes:** consultar el corte, totales, distribución por curso, hora e incidencias. Actualizar consulta el resultado ya publicado; para recalcular se utiliza el script analítico, con aplicación pausada.
5. Filtrar matrículas por curso y días UTC. `Ver matrículas` desde un alumno añade un filtro identificable que puede quitarse. `Limpiar` restablece todos los filtros.

Las fechas de registro y matrícula se presentan en America/Lima. Los filtros diarios conservan el contrato UTC de la API y lo indican en sus etiquetas. Los listados muestran 20 registros por página; se solicita uno adicional para habilitar `Siguiente`, sin inventar un total global. El selector de alumnos también tiene búsqueda y paginación: permite seleccionar alumnos fuera de la primera página.

Hay estados de carga, resultados vacíos, validación, servicio no disponible y reintento. Los formularios bloquean envíos simultáneos mientras esperan la respuesta; PostgreSQL sigue siendo la garantía de unicidad. Ante una respuesta de red incierta, se indica consultar el listado antes de reintentar. No se reintentan escrituras automáticamente.

Los diálogos permiten navegación por teclado, foco inicial y cierre con Escape cuando no hay un envío en curso. La página se adapta a pantallas estrechas; las tablas conservan desplazamiento horizontal dentro de su contenedor.

## Implementación

- HTML, CSS, JavaScript y favicon locales en `sistema/api/app/static/`; sin compilación, fuentes externas, CDN ni nuevas dependencias de ejecución.
- FastAPI sirve el documento en `/` y los recursos en `/assets/`; interfaz y API comparten origen/puerto. Se usa `StaticFiles` según la [documentación oficial](https://fastapi.tiangolo.com/tutorial/static-files/).
- El resumen JSON está en `/api/v1`; se deshabilitan `/docs`, `/redoc` y `/openapi.json`. La configuración interna conserva referencias técnicas; no aparecen etiquetas del trabajo ni versiones en el producto. Ver [Normas de presentación](NORMAS_PRESENTACION.md).
- Las vistas usan `#cursos`, `#alumnos`, `#matriculas` y `#reportes`. Una recarga conserva la vista; filtros y selección son estado temporal de pantalla. Los datos persistentes se consultan nuevamente en PostgreSQL.
- El contenido de alumnos/cursos se inserta como texto mediante DOM; los mensajes de validación se muestran en español. Las respuestas antiguas de búsqueda no reemplazan resultados de una solicitud más reciente.
- Se conserva puerto 8010, aislamiento y cuotas de API; migración 003 normaliza el catálogo y etiquetas de alumnos generados, y 004 añade resultados persistentes.

## Evidencias y reproducción

- [24 comprobaciones del navegador](../evidencias/local/etapa-03-navegador.json): búsquedas, alumno, matrícula, duplicados, filtros, recarga, paginación, selector, teclado, ancho 390 × 844 y reintento después de una interrupción manual de PostgreSQL.
- [34 casos de regresión HTTP/SQL](../evidencias/local/etapa-02-20261207151209426840.json): integridad, concurrencia, migración y restauración; [salida de consola](../evidencias/local/etapa-03-regresion-api.txt).
- [Recursos HTTP y restauración](../evidencias/local/etapa-03-http-restauracion.json): seis rutas HTTP 200, igualdad de 3 cursos, 28 alumnos, 28 matrículas, registro de migración y tres secuencias en una base independiente del mismo servidor.
- Capturas: [cursos](../evidencias/local/etapa-03-cursos.jpg), [alumnos](../evidencias/local/etapa-03-alumnos.jpg), [matrículas](../evidencias/local/etapa-03-matriculas.jpg), [correo repetido](../evidencias/local/etapa-03-correo-duplicado.jpg), [matrícula repetida](../evidencias/local/etapa-03-matricula-duplicada.jpg), [servicio no disponible](../evidencias/local/etapa-03-servicio-no-disponible.jpg) y [vista estrecha final](../evidencias/local/etapa-03-cursos-estrecho.jpg).

```powershell
.\scripts\iniciar-local.ps1
python -B scripts/verificar_matriculas.py
python -B scripts/verificar_interfaz.py
```

Las pruebas del navegador se realizaron sobre los controles visibles, no mediante llamadas directas que sustituyeran los formularios. Para repetirlas: crear un alumno ficticio con correo nuevo, repetir el correo en mayúsculas, matricularlo, repetir la matrícula, filtrar, recargar y comprobar los avisos. La evidencia JSON registra los casos efectivamente observados; los comandos anteriores verifican HTTP/SQL, no automatizan el navegador.

Para preparar más de una página de datos: `python -B scripts/preparar_datos_interfaz.py`. Cada ejecución **añade y conserva** 21 alumnos y 21 matrículas ficticios, guarda el dataset y respalda la base; no hace falta ejecutarlo para utilizar las pantallas. La sesión también conserva un alumno/matrícula creados desde navegador y tres alumnos/matrículas de la regresión. No se limpia ningún dato de prueba.

Incidencias corregidas: el adorno del banner se ocultó en anchos menores a 450 px para evitar solapamientos; el indicador de conexión se actualiza tras una consulta satisfactoria al reintentar. La captura inicial estrecha se conserva para trazabilidad.

La pausa/reanudación manual del paso 3 verifica mensajes y reintento. Después, el paso 5 incorporó Kubernetes y comprobó sustitución de un pod. El paso 6 añadió [Spark y reportes comprobados](ANALITICA_Y_REPORTES.md). Monitoreo implementado y probado por API; inspección visual del panel pendiente; escalado y pruebas integradas del paso 8 comprobados; ninguna de estas pruebas demuestra disponibilidad ante el fallo físico de la PC.

## Presentación y reportes comprobados en el paso 6

[Revisión de navegador](../evidencias/presentacion/revision-navegador.json): cuatro vistas, formularios sin guardar registros y actualización del reporte, sin notas internas ni desborde en el ancho observado de 1868 px; sin errores de consola observados. No se repitió la prueba estrecha histórica. Nuevas capturas de [cursos](../evidencias/presentacion/cursos-completo.jpg), [alumnos](../evidencias/presentacion/alumnos.jpg), [matrículas](../evidencias/presentacion/matriculas.jpg) y [reportes](../evidencias/presentacion/reportes.jpg). Las capturas del paso 3 se conservan como histórico interno, no para insertarlas como pantallas actuales en entregables.

## Corrección y revisión previa

Se separó el identificador del símbolo `icon-refresh` del botón `refresh`: el manejador JavaScript seleccionaba el símbolo porque compartían ID. El HTML servido tiene IDs únicos, referencias SVG existentes y el destino de Actualizar es un botón. Código/recursos publicados iguales al repositorio y sintaxis JavaScript comprobados. La herramienta de control visual volvió a fallar; esta revisión no afirma un clic nuevo ni una captura del navegador. [Resultados y límites](REVISION_PREVIA_AL_INFORME.md).

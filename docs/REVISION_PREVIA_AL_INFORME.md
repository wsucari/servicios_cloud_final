# Revisión previa al informe y presentación

Documento interno de control. Fecha: **2026-12-07, America/Lima**. Esta revisión no genera todavía el informe ni las diapositivas y no acredita una entrega completa.

## Resultado

**La base técnica permite iniciar la redacción con salvedades; todavía no está lista para entregar ni para afirmar cumplimiento total de la guía.** Aplicación actualizada en las dos réplicas, datos intactos y consultas del seguimiento comprobadas. Persisten brechas y evidencias visuales pendientes.

| Área revisada | Resultado y evidencia |
| --- | --- |
| Guía original | Cuatro páginas extraídas y revisadas visualmente, sin alterar el PDF. [Fuente](../Proyecto_Final_Indicaciones.pdf); copias de lectura en [tmp/revision-previa](../tmp/revision-previa/). |
| Aplicación publicada | HTML/CSS/JS/favicon coinciden con el código; cuatro vistas y formularios, identificadores únicos, referencias SVG válidas y sintaxis JS correcta. |
| API y balanceo | Salud/disponibilidad, lecturas de cursos/alumnos/matrículas/reportes, rutas deshabilitadas y rechazo de entradas inválidas; respuestas observadas en ambas réplicas. [Comprobaciones](../evidencias/revision-previa/revision.json). |
| Datos e integridad | 3 cursos, 36 alumnos, 36 matrículas, 3 migraciones y 1 reporte; cuatro secuencias sin cambios. Restricciones normalización/UNIQUE presentes y sin duplicados. SHA de migraciones igual al aplicado. |
| Spark y reportes | SHA de fuentes, referencias de ambos datasets, tareas de dos ejecutores, caché, DAG guardado y reporte publicado coherentes. Se revisan artefactos existentes; no se ejecuta otro lote. |
| Carga/fallo | Registros de las 2700 lecturas HTTP 200, política 2→3→2 y recuperación de pod en 16.668 s íntegros. Ensayo histórico anterior a la corrección de interfaz; no se repitió carga/fallo en esta revisión. |
| Monitoreo | Seis objetivos saludables; diez consultas Grafana con respuesta sin error, aprovisionamiento coincidente con archivo y posiciones sin solapamiento. Esto no sustituye inspección visual de renderizado. |
| Infraestructura empresarial | Cálculos y fuentes del diseño reproducidos sin cambios; TCO físico USD 76 767.31 y Azure USD 55 708.91, bajo los supuestos documentados. No son gastos efectuados ni cotización completa. |
| Respaldos y archivos | Cierre con volcado lógico actualizado, restauración en base independiente, archivo de monitoreo con servicios detenidos y auditoría de SHA/cobertura. [Resultado de cierre](../evidencias/revision-previa/cierre.json). |

La [revisión automatizada](../scripts/revisar_preentrega.py) realiza lecturas y dos escrituras con entrada inválida rechazadas antes de SQL. No crea alumnos, matrículas ni reportes y comprueba al final igualdad de filas y secuencias. No es una prueba de capacidad máxima ni una demostración de caída física.

## Correcciones realizadas

1. **Botón Actualizar:** el icono SVG y el botón compartían `id="refresh"`. `querySelector` encontraba primero el símbolo SVG, asociando el manejador al elemento equivocado. Se renombra solo el símbolo a `icon-refresh` y su referencia; el botón conserva su ID. Se verifican unicidad y tipo del destino del evento en el HTML realmente servido. No se afirma haber repetido un clic visual, porque el control del navegador no estuvo disponible.
2. **Indicadores Grafana:** disponibilidad usa rojo para 0 y verde para 1; réplicas distingue 0/1/2; p95 usa referencias de 0.8/1 s. Se elimina la interpretación del umbral genérico 80 para esos indicadores y se identifica la ausencia de muestras. CPU describe el porcentaje de un núcleo, coherente con la cuota de 0.4 CPU. Son colores/etiquetas, no reglas de alerta ni nuevas garantías de servicio. Archivo aprovisionado y respuesta API comprobados. [Umbrales Grafana](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/configure-thresholds/), [panel Stat](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/stat/).
3. **Verificador antiguo:** `verificar_local.py` marcaba OpenAPI como disponible sin comprobarlo, aunque actualmente está deshabilitado. Ahora verifica HTTP 404 de los tres recursos técnicos antes de registrar ese estado. No se cambian resultados históricos del primer paso.
4. **Documentación:** corregidos estados obsoletos que aún dejaban pendientes los pasos 8/9 o anunciaban YAML futuros; matriz R06 precisa la falta de evidencia del DAG en la interfaz de telemetría. Actualización técnica interna de API/imagen a 0.6.1; no se añade esa referencia a textos visibles.

Se conservan los intentos de auditoría: el primero detectó el ID duplicado; el segundo leyó JSON con codificación implícita de Windows y se corrigió a UTF-8, sin corrupción de datos; el tercero envió una consulta Grafana sin Content-Type JSON y se corrigió. Los dos últimos eran errores del nuevo auditor, no fallos de los servicios. En el cierre se adaptó la inspección de SQLite al almacén `resource.spec` usado por esta instalación, en lugar de asumir que el panel estaba en la tabla heredada vacía `dashboard`; el respaldo sí contenía el panel actual. [Registros](../evidencias/revision-previa/). El resultado definitivo está separado de esos intentos fallidos.

## Pendientes antes de cerrar los entregables

| Prioridad | Pendiente | Acción concreta |
| --- | --- | --- |
| Alta | Cuotas de almacenamiento/red, R03 parcial | Definir e implementar límites de capacidad/tasa apropiados y verificarlos, o conservar expresamente la brecha. Retención, aislamiento, tamaños presupuestados y ResourceQuota de CPU/RAM no son una cuota efectiva de disco ni de velocidad de red. No se afirma una imposibilidad del runtime sin ensayarla. |
| Alta | Grafana, R07 | Abrir el panel, revisar sus diez visualizaciones, unidades/colores y guardar capturas reales legibles. La API responde, pero no prueba la composición final de la pantalla. |
| Alta | Spark UI, R06 | Abrir la interfaz de una ejecución/historial válido, auditar su DAG y guardar captura. Existen datos del DAG y tareas/caché, pero falta esa evidencia visual pedida expresamente en las páginas 2/3 de la guía. No publicar una figura creada a partir de JSON como si fuera Spark UI. |
| Alta | Adaptación exclusivamente local, R01/R02 | Mantener la diferencia frente al despliegue híbrido/cloud. No hay conformidad del docente registrada. No contratar ni desplegar nube para intentar cerrar esta brecha sin una nueva decisión del usuario. |
| De cierre | Autores, fecha y entregables | Completar integrantes/fecha; redactar informe, preparar máximo diez diapositivas, guion y ensayo de demostración. No inventar datos de carátula. |

El control visual volvió a fallar: no había navegador conectado; el acceso nativo no proporcionó geometría de entrada válida y su imagen no correspondía a la ventana seleccionada. Se detuvo ese recorrido, sin usar coordenadas ajenas ni guardar contenido de otras aplicaciones. [Registro](../evidencias/revision-previa/acceso-visual.json). No se fabrican capturas ni se marca esa inspección como aprobada.

## Evidencias utilizables y límites

- Las [capturas de presentación](../evidencias/presentacion/) muestran la identidad corregida. Se revisaron las imágenes de cursos y reportes; reflejan su fecha/corte, no una inspección nueva del navegador. No usar capturas anteriores con etiquetas internas.
- El reporte conserva **35 matrículas en su corte**, mientras el registro actual contiene **36**. Es coherente con un análisis por lotes fechado; no recalcularlo ni sustituir cifras silenciosamente para aparentar igualdad.
- Los errores del reporte incluyen respuestas 404/409/422 de pruebas deliberadas; no describen disponibilidad de clientes reales. El ensayo de carga tuvo su propia ventana y 2700 lecturas exitosas.
- Las capturas Docker y figuras de rendimiento prueban sus respectivos datos; no sustituyen Grafana o Spark UI. Se conserva también la captura Docker de espera y se evita usarla para mostrar mediciones.
- La PC tiene 7.83 GiB físicos y Docker 3.74 GiB. Se mantiene Spark por turnos; no se demuestra toda la pila simultánea ni continuidad ante pérdida del equipo. No se cambió WSL ni se cerraron aplicaciones del usuario en esta sesión.
- El diseño empresarial de tres hosts, sus objetivos RTO/RPO y sus costos siguen siendo propuestas. La corrección de interfaz no los implementa.

La redacción puede avanzar con lo probado y las salvedades. Para declarar la entrega lista deben cerrarse las evidencias y decisiones pendientes, revisar los documentos finales y ensayar los cambios de modo y el fallo controlado.

# Presentación en Canva

## Solicitud y alcance

El usuario autorizó crear una presentación de máximo diez diapositivas basada en el informe, usando sus imágenes y sin textos internos. La conexión se comprobó mediante la importación de archivos del repositorio a la biblioteca de Canva. El sistema y sus datos de negocio no se despliegan ni se operan en Canva.

## Contenido preparado

1. INUDI Perú: gestión de matrículas y análisis de actividad.
2. Integridad y rechazo de matrículas duplicadas.
3. Arquitectura efectivamente ejecutada.
4. Procesamiento de actividad con Spark.
5. Monitoreo con Prometheus y Grafana.
6. Carga, escalado y recuperación de un pod.
7. Cuotas de disco/red y recuperación de respaldos.
8. Centro de datos empresarial propuesto.
9. Comparación técnica y económica a 36 meses.
10. Conclusiones y evolución técnica.

## Evidencia y límites

- [Recursos importados](../evidencias/presentacion-canva/recursos.json): ocho imágenes originales del informe, con identificadores de Canva. No se fabricaron pantallas ni mediciones.
- [Solicitud técnica conservada](../tmp/presentacion-canva/solicitud.txt): instrucciones de composición y contenido; documento interno que no se incorpora a las diapositivas.
- La ejecución real corresponde a una sola PC y a datos simulados; las alternativas física y cloud permanecen como diseños comparativos.
- Las capturas Grafana y las mediciones de carga son históricas, previas a las cuotas finales. El indicador de la sonda no se interpreta como SLA.
- No se afirma continuidad frente al apagado de la PC ni conmutación automática del PostgreSQL ejecutado.
- El texto del diseño y las notas deben revisarse para evitar etiquetas de preparación, datos administrativos o referencias a asistentes.

## Estado

Presentación creada, guardada y revisada: **10 diapositivas 16:9**, con ocho imágenes originales y texto nativo editable. Las capturas conservan sus imágenes; no se afirma edición individual de los elementos dentro de ellas.

- [Presentación final en Canva](https://www.canva.com/d/U5vBy69cEh8RmYE), diseño `DAHdJoNdcYc`.
- [Copia PDF de la composición](<../entregables/presentacion/Diapositivas - Proyecto Final.pdf>).
- [Revisión](../evidencias/presentacion-canva/revision.json), [lectura del diseño guardado](../evidencias/presentacion-canva/diseno.json) y [previsualizaciones de Canva](../evidencias/presentacion-canva/canva/).
- [Composición y encuadres](../evidencias/presentacion-canva/composicion.json) y [script reproducible](../scripts/presentacion_inudi.py). Los originales se conservan intactos; los encuadres mantienen componentes, ejes y leyendas pertinentes.

Se inspeccionaron las diez páginas del PDF y de Canva. La importación omitió «lecturas» en el total de solicitudes; se repuso, se revisó la vista previa y se comprobó el guardado. Cifras principales, notas vacías y ausencia de textos internos contrastadas con la lectura posterior. El PDF conserva la composición fuente; no se presenta como una exportación posterior de Canva.

El primer diseño generado reinterpretó etiquetas y copió una instrucción. No se utiliza como entregable; su referencia y texto se conservan únicamente en `tmp/presentacion-canva/generacion-no-utilizada.json`. Las consultas de edición con campos no expuestos por el esquema público fueron rechazadas sin cambios; la transacción se canceló. La importación del PDF con imágenes originales sustituyó esa vía. Solo `DAHdJoNdcYc` es la presentación final enlazada.

Antes de sincronizar se solicitó exportar monitoreo, pero Docker no tenía endpoint Linux disponible. El script volvió sin crear archivo; no se iniciaron servicios ni se declaró un respaldo nuevo. Se conserva el archivo de monitoreo `20261207T213411050926Z`, SHA-256 `65571b353880ae54f14aa105d0de9fb51c95cddea1d9c7980e686948a98a4ddf`. La sesión no produjo datos nuevos del sistema.

## Persistencia

Sesión documental, sin escrituras de negocio ni cambios de servicios. SHA-256 del SQL `datos/respaldos/inudi-20261207T213402657510Z.sql` comprobado: `5cfefd1ecbabdb87b99189e5e237fa10331845de0d2b012721326d55a6575f84`. Coincide con la [restauración independiente existente](../evidencias/cuotas/restauracion-sql-ultimo.json); no se repite una restauración ni se presenta como nueva prueba.

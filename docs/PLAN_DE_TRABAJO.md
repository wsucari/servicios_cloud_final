# Plan de trabajo

Las tareas se marcan únicamente con evidencia real. Fecha inicial: 2026-12-04, America/Lima.

## Etapa 0: base del proyecto

- [x] Revisar la guía principal y los 24 PDF recibidos.
- [x] Conservar el repositorio Git, su historial y su remoto existentes.
- [x] Documentar caso propuesto, requisitos, arquitectura y entregables.
- [x] Establecer la política de versionar todo y registrar futuras anotaciones.
- [x] Preparar carpetas para sistema, infraestructura, datos, evidencias y entregables.
- [ ] Verificar las herramientas de auditoría y sincronizar la documentación con el remoto.

## Etapa 1: decisiones y recursos

- [ ] Cerrar el alcance del caso de matrículas y actividad de INUDI.
- [ ] Revisar RAM, CPU y almacenamiento disponibles en ambos equipos.
- [ ] Comprobar elegibilidad, restricciones y vigencia de créditos cloud.
- [ ] Elegir proveedor y estimar el consumo antes de crear recursos.
- [ ] Definir carga de prueba, dataset, criterios de éxito y alcance del fallo.
- [ ] Registrar integrantes y fecha calendario de entrega.

## Etapa 2: aplicación local

- [ ] Implementar catálogo, registro y consulta de matrículas.
- [ ] Implementar persistencia y validación de duplicados.
- [ ] Generar datos y logs de prueba reproducibles.
- [ ] Crear exportación y restauración de base de datos dentro del repositorio.
- [ ] Integrar el respaldo consistente en la sincronización cuando exista la base de datos.
- [ ] Verificar que otro entorno pueda iniciar y restaurar el trabajo documentado.

## Etapa 3: contenedores y orquestación

- [ ] Crear Dockerfiles y documentar construcción/ejecución.
- [ ] Configurar y comprobar CPU, RAM, almacenamiento y red.
- [ ] Preparar manifiestos, réplicas y balanceo.
- [ ] Documentar la distribución de cargas y los datos persistentes.

## Etapa 4: procesamiento distribuido

- [ ] Desplegar Spark Master y 2 Workers con cuotas declaradas.
- [ ] Implementar el pipeline PySpark y el acceso al dataset.
- [ ] Ejecutar con `spark-submit` y validar resultados.
- [ ] Guardar evidencia de etapas, tareas, DAG y uso de memoria.

## Etapa 5: monitoreo y resiliencia

- [ ] Desplegar Prometheus, exportadores y Grafana.
- [ ] Instrumentar CPU, RAM, latencia y disponibilidad.
- [ ] Definir y ejecutar la política de escalabilidad con carga controlada.
- [ ] Ejecutar el fallo controlado y medir recuperación automática.
- [ ] Conservar resultados, comandos y capturas antes/durante/después.

## Etapa 6: nube y red

- [ ] Aprovisionar red y componentes en el proveedor elegido.
- [ ] Verificar segmentación pública/privada y acceso al almacenamiento.
- [ ] Desplegar la versión integrada y repetir las pruebas necesarias.
- [ ] Registrar consumo, costos y procedimiento de cierre de recursos.

## Etapa 7: data center e informe

- [ ] Dimensionar red, cómputo, almacenamiento, energía/UPS y climatización.
- [ ] Comparar solución física y nube con supuestos equivalentes.
- [ ] Completar el informe usando evidencias reales.
- [ ] Auditar cada requisito y registrar limitaciones.

## Etapa 8: entrega y sustentación

- [ ] Preparar un máximo de 10 diapositivas de alto contraste.
- [ ] Preparar y ensayar la demo en vivo, incluido el fallo controlado.
- [ ] Verificar que los integrantes pueden explicar las decisiones.
- [ ] Probar recuperación del repositorio y de los datos en el segundo equipo.
- [ ] Subir los entregables antes de la sesión 35 de la semana 18.

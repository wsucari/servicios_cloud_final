# Plan de trabajo

Las tareas se marcan únicamente con evidencia real. Fecha inicial: 2026-12-04, America/Lima.

## Etapa 0: base del proyecto

- [x] Revisar la guía principal y los 24 PDF recibidos.
- [x] Conservar el repositorio Git, su historial y su remoto existentes.
- [x] Documentar caso propuesto, requisitos, arquitectura y entregables.
- [x] Establecer la política de versionar todo y registrar futuras anotaciones.
- [x] Preparar carpetas para sistema, infraestructura, datos, evidencias y entregables.
- [x] Verificar las herramientas de auditoría y sincronizar la documentación con el remoto.

## Etapa 1: decisiones y recursos

- [x] Iniciar el caso de matrículas y actividad de INUDI con primera etapa de catálogo y persistencia.
- [x] Revisar RAM y CPU de la PC actual: aproximadamente 7.8 GiB y 12 procesadores lógicos.
- [ ] Revisar capacidad y espacio de la laptop; completar dimensionamiento de ambos equipos.
- [ ] Comprobar elegibilidad, restricciones y vigencia de créditos cloud.
- [ ] Elegir proveedor y estimar el consumo antes de crear recursos.
- [ ] Definir carga de prueba, dataset, criterios de éxito y alcance del fallo.
- [ ] Registrar integrantes y fecha calendario de entrega.

## Etapa 2: aplicación local

- [x] Implementar API y catálogo persistente de cursos ficticios.
- [x] Implementar alumnos, registro/consulta de matrículas y validación de duplicados, incluida concurrencia.
- [x] Actualizar bases existentes con migración versionada sin reinicializar cursos.
- [ ] Implementar la interfaz web sobre los endpoints locales.
- [x] Preparar tres cursos iniciales reproducibles y logs locales de la API.
- [ ] Generar dataset histórico para el procesamiento distribuido.
- [x] Crear exportación y restauración SQL consistente dentro del repositorio.
- [x] Integrar el respaldo consistente en la sincronización de Git.
- [x] Verificar datos restaurados en otra base del servidor local.
- [ ] Verificar el arranque y restauración reales en la laptop.

## Etapa 3: contenedores y orquestación

- [x] Crear Dockerfile de la API y Compose local con PostgreSQL; documentar construcción/ejecución.
- [ ] Contenerizar los demás componentes conforme se implementen.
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

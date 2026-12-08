# Índice del informe técnico

## 1. Resumen ejecutivo

1.1. Título del sistema.

1.2. Caso empresarial: plataforma de cursos y proceso de matrículas.

1.3. Problema simulado, necesidades y objetivos.

1.4. Alcance de la solución, entorno de ejecución y limitaciones.

1.5. Resumen de la solución y resultados obtenidos.

## 2. Arquitectura de la solución

2.1. Requerimientos funcionales y técnicos.

2.2. Modelo de ejecución y justificación de los servicios.

2.3. Topología, direccionamiento, accesos y aislamiento de redes locales; diferencias frente a subredes cloud.

2.4. Servicios de aplicación, contenedores, clúster, réplicas y balanceo.

2.5. Almacenamiento, persistencia y flujo de datos; modelo de cursos, alumnos y matrículas e integridad de duplicados.

2.6. Procesamiento distribuido con Spark y pipeline analítico.

2.7. Monitoreo, escalabilidad y patrones cloud aplicados.

2.8. Justificación de decisiones y puntos únicos de fallo identificados.

2.9. Capacidad del equipo, distribución de servicios y límites de la configuración.

## 3. Diseño de data center empresarial

3.1. Supuestos de carga, crecimiento y disponibilidad.

3.2. Dimensionamiento de cómputo y memoria.

3.3. Capacidad y rendimiento del almacenamiento.

3.4. Red, conectividad y redundancia.

3.5. Energía, UPS y respaldo.

3.6. Climatización y gestión térmica.

3.7. Esquema de la infraestructura física propuesta.

3.8. Matriz técnica y económica teórica de solución física frente a nube, sin despliegue externo.

3.9. Fuentes, periodo de comparación y límites de la estimación.

## 4. Implementación y pruebas de resiliencia

4.1. Entorno y procedimiento reproducible de ejecución.

4.2. Comandos, migraciones de base de datos y configuración de contenedores y orquestación.

4.3. Dataset y validación del procesamiento distribuido.

4.4. Evidencia de `spark-submit`, etapas, tareas y DAG.

4.5. Dashboards y métricas observadas.

4.6. Prueba de carga y comportamiento de la escalabilidad.

4.7. Fallo controlado: condiciones, recuperación, mediciones y resultado.

4.8. Recuperación local: respaldo, restauración en otra base y después en contenedores/volumen nuevos, igualdad de datos/secuencias, tiempo medido y reanudación intacta del principal; distinguir recuperación manual y fallo físico.

4.9. Incidencias, correcciones y limitaciones de la solución.

4.10. Interfaz: cursos, alumnos, matrículas y reportes; validaciones, duplicados, paginación y evidencias de uso.

4.11. Inventario de CPU/RAM/discos, cuotas ext4/TBF, prueba ENOSPC, transferencia medida, respaldos consistentes y modos secuenciales de operación.

4.12. Kubernetes: nodo, Deployment/Service, dos réplicas, sondas, cuotas/políticas, balanceo observado, sustitución del pod y conservación de datos.

4.13. Análisis de matrículas y actividad: procedencia de las entradas, escenario generado separado, referencia independiente, tareas distribuidas, caché en memoria y resultados consultables.

4.14. Seguimiento de servicios: indicadores, alcance de CPU/RAM, retención, consumo observado, consultas y restauración del historial.

4.15. Carga y adaptación de réplicas: protocolo, solicitudes, latencia, errores, recursos, fallo controlado, recuperación de pods e integridad/restauración de datos.

## 5. Conclusiones y recomendaciones técnicas

5.1. Cumplimiento comprobado de objetivos/requisitos, adaptaciones y brechas de alcance.

5.2. Rendimiento y latencia observados.

5.3. Tolerancia a fallos y recuperación demostrada.

5.4. Costos y oportunidades de optimización.

5.5. Mejoras futuras justificadas.

## Referencias y anexos de apoyo

- Bibliografía y documentación técnica utilizadas.
- Enlace al repositorio y referencia del código fuente.
- Inventario de configuraciones y scripts.
- Datos de prueba y explicación de su generación.
- Evidencias complementarias y resultados detallados.

## Material disponible para la sección 3

[Diseño del data center](DISENO_DATA_CENTER.md), [comparación técnica y económica](COMPARACION_TECNICA_Y_ECONOMICA.md), [fuentes](FUENTES_DISENO.md), [tablas generadas](../datos/diseno/TABLAS.md) y [figuras](../evidencias/diseno/figuras/). Incorporar carga/crecimiento, reservas normales/degradadas, rack/red, energía/UPS/frío, CAPEX/OPEX a 36 meses, sensibilidad y límites. Diferenciar la propuesta empresarial de lo medido en la PC y no presentar compras, SLA o infraestructura cloud como ejecutados. Redacción por chat entregada y diapositivas preparadas; PDF de 48 páginas incorporado y revisado.

## Control antes de completar los documentos

Usar las [cuotas verificadas](CUOTAS_DISCO_Y_RED.md), las [capturas reales revisadas](../evidencias/capturas/README.md) y la [revisión previa actualizada](REVISION_PREVIA_AL_INFORME.md). No insertar una captura de espera como medición, ni diagramas derivados como capturas de interfaces; identificar el corte de 35 matrículas frente a las 36 actuales.

## Imágenes seleccionadas

[Inventario de 18 figuras y capturas](IMAGENES_INFORME.md), con marcadores numerados para el texto solicitado en el chat. Las nuevas figuras explican arquitectura, modelo de datos y flujo analítico sin añadir servicios ni alterar evidencias históricas. El contenido solicitado por chat y el archivo final PDF/DOCX son entregables distintos; no se verificó una paginación maquetada.

## Presentación preparada

La [presentación en Canva](PRESENTACION_CANVA.md) está creada y revisada: diez diapositivas, ocho imágenes originales y copia PDF. Esta actualización reemplaza la mención anterior a diapositivas pendientes. La redacción del informe se entregó por chat; su PDF de 48 páginas fue incorporado; ver [revisión de los entregables](REVISION_ENTREGABLES.md).

# Índice del informe técnico

Base: sección 4.1 de [la guía](../Proyecto_Final_Indicaciones.pdf). Los cinco capítulos principales corresponden a su estructura; las subsecciones organizan el desarrollo propuesto para INUDI.

Actualización 2026-12-07: la ejecución será completamente local. El capítulo 2 adapta el apartado de arquitectura cloud de la guía a un laboratorio local y explica esa diferencia; no se afirma despliegue externo ni aceptación académica no documentada.

## 1. Carátula y resumen ejecutivo

1.1. Curso, docente, integrantes y fecha.

1.2. Caso empresarial: plataforma de cursos y proceso de matrículas.

1.3. Problema simulado, necesidades y objetivos.

1.4. Alcance local, diferencia frente al sistema real y adaptación del despliegue pedido en la guía.

1.5. Resumen de la solución y resultados obtenidos.

## 2. Arquitectura de la solución: laboratorio local

2.1. Requerimientos funcionales y técnicos.

2.2. Modelo de ejecución local y correspondencia conceptual con modelos de servicio.

2.3. Topología, direccionamiento, accesos y aislamiento de redes locales; diferencias frente a subredes cloud.

2.4. Servicios de aplicación, contenedores, clúster, réplicas y balanceo.

2.5. Almacenamiento, persistencia y flujo de datos; modelo de cursos, alumnos y matrículas e integridad de duplicados.

2.6. Procesamiento distribuido con Spark y pipeline analítico.

2.7. Monitoreo, escalabilidad y patrones cloud aplicados.

2.8. Justificación de decisiones y puntos únicos de fallo identificados.

2.9. Capacidad de esta única PC, distribución de servicios en contenedores y límites del laboratorio.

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

## 4. Bitácora de implementación y pruebas de resiliencia

4.1. Entorno, versiones y procedimiento reproducible de despliegue local.

4.2. Comandos, migraciones de base de datos y configuración de contenedores y orquestación.

4.3. Dataset y validación del procesamiento distribuido.

4.4. Evidencia de `spark-submit`, etapas, tareas y DAG.

4.5. Dashboards y métricas observadas.

4.6. Prueba de carga y comportamiento de la escalabilidad.

4.7. Fallo controlado: condiciones, recuperación, mediciones y resultado.

4.8. Recuperación local: respaldo, restauración en otra base y después en contenedores/volumen nuevos, igualdad de datos/secuencias, tiempo medido y reanudación intacta del principal; distinguir recuperación manual y fallo físico.

4.9. Incidencias, correcciones y limitaciones del prototipo.

4.10. Interfaz local: flujo de cursos, alumnos y matrículas; validaciones, duplicados, paginación y evidencias de navegador. Ver [Pantallas locales](INTERFAZ_LOCAL.md).

4.11. Inventario de CPU/RAM/discos, muestras de consumo, cuotas cgroup, conectividad y modos secuenciales de operación. Ver [Recursos y recuperación](RECURSOS_Y_RECUPERACION_LOCAL.md).

4.12. Kubernetes local: nodo, Deployment/Service, dos réplicas, sondas, cuotas/políticas, balanceo observado, sustitución del pod, logs persistidos y conservación/restauración SQL. Ver [Kubernetes local](KUBERNETES_LOCAL.md).

## 5. Conclusiones y recomendaciones técnicas

5.1. Cumplimiento comprobado de objetivos/requisitos, adaptaciones y brechas de alcance.

5.2. Rendimiento y latencia observados.

5.3. Tolerancia a fallos y recuperación demostrada.

5.4. Costos y oportunidades de optimización.

5.5. Mejoras futuras justificadas.

## Referencias y anexos de apoyo

- Bibliografía y documentación técnica utilizadas.
- Enlace al repositorio y versión/commit de la entrega.
- Inventario de configuraciones y scripts.
- Datos de prueba y explicación de su generación.
- Evidencias complementarias y resultados detallados.

Las referencias y los anexos son elementos de apoyo recomendados. No se ha fijado una extensión del informe porque la guía no impone un número de páginas.

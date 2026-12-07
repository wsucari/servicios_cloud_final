# Protocolo de carga, escalado y recuperación

Definido antes del ensayo del 2026-12-07, America/Lima. Instrucción: probar sobre esta PC, conservar todo y tomar capturas. Parámetros en `config/pruebas/carga.json`; cada ejecución guarda su copia y huellas. No modificar los criterios retrospectivamente para convertir un fallo en aprobación.

## Condiciones y fases

- Kubernetes con dos API, PostgreSQL, Prometheus y Blackbox activos. Spark detenido. Grafana se pausa durante el ensayo y se reanuda al terminar para consultar el historial; su objetivo de scrape aparecera inactivo durante ese intervalo, sin confundirlo con la disponibilidad de matriculas. No se modifican Minikube, kubeconfig global ni volúmenes de negocio.
- Respaldo previo y snapshot de cinco tablas/cuatro secuencias. Crear un alumno ficticio y probar ocho matrículas concurrentes del mismo par: una creación y siete conflictos; conservar el alumno/matrícula y dataset.
- Reposo sin generador: 20 s. Carga fija: 12 solicitudes/s durante 60 s sobre dos réplicas. Carga con controlador: mismo tráfico durante 90 s; permitir subir a tres.
- Continuar a 12 solicitudes/s durante 75 s. A los 10 s, eliminar de forma forzada **un pod sin estado** previamente identificado; conservar sus logs. Kubernetes debe crear otro UID y recuperar tres pods listos dentro de 60 s. No es caída del host ni prueba de recuperación de PostgreSQL.
- Retirar el tráfico durante 135 s para observar reducción automática a dos réplicas.
- Tráfico de lectura mezclado: cursos, alumnos, matrículas, reportes y consulta de la matrícula de prueba. Máximo ocho operaciones HTTP simultáneas; timeout 3 s; no reintentar errores de transporte. Registrar también envíos descartados por falta de capacidad del generador.

## Política de escalado elegida

Controlador local acotado que consulta Prometheus cada 5 s; no se instala HPA, métricas-server ni un adaptador adicional. Es una decisión para ahorrar recursos en esta PC, no una tecnología impuesta por la guía. Actúa únicamente mientras se ejecuta el controlador/ensayo; no queda un proceso residente al cerrar.

- De dos a tres réplicas si la tasa total GET de negocio supera 6/s durante 15 s, con métricas recientes y al menos 512 MiB libres en Windows.
- De tres a dos si baja de 1/s durante 45 s. Enfriamiento mínimo entre cambios: 60 s. Si faltan métricas, no cambiar réplicas.
- La tasa usa `sum(rate(...[1m]))`: primero calcular tasa por contador y después sumar, conservando el manejo de reinicios. Los umbrales se eligen para comprobar la reacción; no son capacidad empresarial certificada ni un SLA.
- No superar tres réplicas ni cambiar sus cuotas de 400m/192 MiB. Tres API y un eventual cuarto pod de rollout caben en las cuotas actuales del namespace; el nodo conserva 2 CPU/2.5 GiB.

## Criterios previos

1. Cada fase con carga: errores inesperados <=1 %, p95 de cliente <=1000 ms y envíos >=90 % del objetivo. Los conflictos 409 deliberados se evalúan aparte.
2. Evidencia de cambio automático 2→3 y 3→2 con valor de la métrica y motivo, y tráfico atendido por las réplicas listas.
3. Recuperación del pod <=60 s; mismo alumno/matrícula y snapshot íntegro antes/después del fallo, cuando solo hay lecturas. Repetir duplicados después, sin nueva matrícula.
4. Abortar carga si Windows libre baja de 384 MiB o el nodo excede 2048 MiB observados. Conservar evidencia del aborto y restaurar el mínimo de réplicas; no cerrar aplicaciones ajenas ni ampliar memoria WSL.
5. Respaldar/restaurar el estado final en otra base y comparar todas las tablas/secuencias. Las secuencias pueden avanzar por rechazos de inserciones fuera de la ventana de fallo; no confundirlo con pérdida de filas.
6. Conservar HTTP por solicitud, muestras, pods, decisiones, eventos, Prometheus, SQL, historial de seguimiento y capturas reales. Separar capturas de gráficos generados a partir de mediciones; no fabricar una captura de Grafana si el navegador no permite revisarlo.

La comparación de latencia entre dos y tres réplicas será descriptiva, con carga equivalente y periodo estable identificado; una sola ejecución no demuestra causalidad, rendimiento máximo ni continuidad ante pérdida física. El informe distinguirá resultados logrados y criterios fallidos.

Ajuste de perfil antes del segundo intento: el primero se detuvo en la precondición, con unos 442 MiB libres frente al requisito de 512 MiB; no llegó a crear registros ni tráfico. Se conservan su protocolo y resultado. Pausar Grafana elevó la memoria libre observada a unos 899 MiB. Se mantienen íntegros los umbrales, carga, concurrencia y criterios de éxito; no se rebaja el margen para aprobar.

Fuentes técnicas: [escalado horizontal Kubernetes](https://kubernetes.io/docs/tasks/run-application/scale-deployment/), [HPA y ventanas de estabilización](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) y [tasas de contadores Prometheus](https://prometheus.io/docs/prometheus/latest/querying/functions/).

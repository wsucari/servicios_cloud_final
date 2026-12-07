# Capturas verificadas

Se capturaron las interfaces reales con Playwright/Chrome sin interfaz, tras autorización explícita del usuario. El navegador restringió las solicitudes a `http://127.0.0.1:3010` y `http://127.0.0.1:18080`. [Script reproducible](../../scripts/capturar_interfaces.cjs). No se generaron imágenes sintéticas ni se modificó su contenido.

| Archivo | Contenido y alcance |
| --- | --- |
| [Grafana superior](grafana/01-panel-superior.png) | Disponibilidad, réplicas, solicitudes, p95, CPU/RAM y principio de las siguientes filas. |
| [Grafana inferior](grafana/02-panel-inferior.png) | CPU/RAM, respuestas, latencia, memoria de seguimiento y comprobación del servicio; completa los diez paneles entre ambas capturas. |
| [Historial Spark](spark/01-historial.png) | Ejecución conservada `app-20261207162627-0000`, no una ejecución en vivo. |
| [Trabajos](spark/02-trabajos.png) | Trabajos de la misma ejecución histórica. |
| [DAG](spark/03-dag.png) | Captura directa del elemento DAG expandido del trabajo 31: etapas 104–107, Exchange, InMemoryTableScan y WriteFiles. Las etapas 104/105 figuran como omitidas por reutilización; no se cuentan como tareas nuevas. |
| [Detalle](spark/04-detalle-trabajo.png) | Contexto completo del trabajo capturado. |

Las dos imágenes de Grafana se revisaron visualmente: unidades, colores, títulos y gráficos legibles, sin errores de panel observados. Reflejan la ventana anterior a migrar a los discos acotados; no prueban rendimiento después de dicha migración. El DAG también se inspeccionó: relaciones y bloques reales visibles, incluida reutilización en memoria. Sus mediciones corresponden al corte conservado de 35 matrículas, frente a las 36 actuales.

Para el informe usar las imágenes de Grafana y el elemento `03-dag.png`. Las pantallas completas de Spark se conservan como contexto técnico y muestran la cabecera nativa de la herramienta. Los manifiestos [Grafana](grafana/capturas.json) y [Spark](spark/capturas.json), HTML y textos registran origen y URL, sin atribuir una figura construida desde JSON a una interfaz.

Los intentos iniciales de control nativo fallaron; se detuvieron antes de cambiar de mecanismo. La autorización explícita permitió únicamente estas dos direcciones. Los perfiles aislados de captura permanecen en `tmp/capturas/` y se versionan junto al trabajo.

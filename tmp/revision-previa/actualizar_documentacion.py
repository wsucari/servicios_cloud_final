"""Alineación de documentos después de la revisión previa; conservar esta sesión."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def replace(path, old, new):
    p = ROOT / path
    text = p.read_text(encoding="utf-8-sig")
    assert old in text, (path, old)
    p.write_text(text.replace(old, new), encoding="utf-8")


def append(path, text):
    p = ROOT / path
    p.write_text(p.read_text(encoding="utf-8-sig").rstrip()+"\n\n"+text.strip()+"\n", encoding="utf-8")


replace("docs/CONFIGURACION.md", "API 0.6.0", "API 0.6.1")
replace("docs/CONFIGURACION.md", "inudi-matriculas-api:0.6.0", "inudi-matriculas-api:0.6.1")
replace("docs/CONFIGURACION.md", "API y PostgreSQL locales; posteriores servicios todavía pendientes.", "PostgreSQL/seguimiento en Compose y API en Kubernetes; Spark por turnos.")
replace("docs/CONFIGURACION.md", "Compose y futuros YAML de Kubernetes local", "Compose y YAML de Kubernetes local implementados")
replace("docs/CONFIGURACION.md", "- Cuotas locales: API 0.5 CPU y 256 MiB; PostgreSQL 1 CPU y 512 MiB.", "- Cuotas en modo Compose alternativo: API 0.5 CPU/256 MiB; en el modo Kubernetes activo, cada API 0.4 CPU/192 MiB (request 100m/96 MiB), dos réplicas. PostgreSQL conserva 1 CPU/512 MiB.")
append("docs/CONFIGURACION.md", """
## Revisión previa a los entregables

API/imagen interna 0.6.1: `icon-refresh` identifica el símbolo SVG y `refresh` el botón; el evento ya no selecciona un identificador duplicado. Imagen reconstruida/importada y dos réplicas actualizadas, sin cambiar cuotas ni migraciones. El texto público no muestra esta referencia técnica. Compose de recuperación usa la misma imagen actual.

Grafana aprovisiona cada 30 s: disponibilidad rojo 0/verde 1, réplicas rojo 0/amarillo 1/verde >=2, p95 verde <0.8 s/amarillo 0.8–<1 s/rojo >=1 s. Sin muestras se etiqueta expresamente; CPU es porcentaje de un núcleo. No hay notificación ni reglas de alerta por este ajuste. Diez consultas, archivo servido y geometría declarada comprobados por API; renderizado/capturas siguen pendientes.

`python -B scripts/revisar_preentrega.py` comprueba datos, código servido, rutas, entradas inválidas, archivos Spark/carga y diez consultas de Grafana sin crear datos de negocio. Conserva resultados en `evidencias/revision-previa/`. No sustituye la prueba de carga, fallo o inspección visual. [Revisión y pendientes](REVISION_PREVIA_AL_INFORME.md).
""")
replace("infraestructura/README.md", "inudi-matriculas-api:0.6.0", "inudi-matriculas-api:0.6.1")
replace("sistema/README.md", "Pasos 0 a 8 probados en su alcance; siguen diseño/comparación y entregables.", "Pasos 0 a 8 probados en su alcance y diseño/comparación del paso 9 documentados; siguen evidencias visuales pendientes y entregables.")
replace("docs/INTERFAZ_LOCAL.md", "inspección visual del panel, escalado y pruebas integradas del paso 8 pendientes", "inspección visual del panel pendiente; escalado y pruebas integradas del paso 8 comprobados")
append("docs/INTERFAZ_LOCAL.md", """
## Corrección y revisión previa

Se separó el identificador del símbolo `icon-refresh` del botón `refresh`: el manejador JavaScript seleccionaba el símbolo porque compartían ID. El HTML servido tiene IDs únicos, referencias SVG existentes y el destino de Actualizar es un botón. Código/recursos publicados iguales al repositorio y sintaxis JavaScript comprobados. La herramienta de control visual volvió a fallar; esta revisión no afirma un clic nuevo ni una captura del navegador. [Resultados y límites](REVISION_PREVIA_AL_INFORME.md).
""")
replace("docs/ANALITICA_Y_REPORTES.md", "Continúa paso 8: carga/escalado/fallo.", "El paso 8 de carga/escalado/fallo ya fue probado y el paso 9 documental está preparado; continúan los entregables y evidencias visuales pendientes.")
append("docs/ANALITICA_Y_REPORTES.md", """
## Evidencia visual del DAG pendiente

La revisión de la guía confirma que pide auditoría del DAG en la interfaz de telemetría/Spark UI. JSON, eventos y Mermaid conservados demuestran datos del DAG, tareas y caché, pero no sustituyen la captura de esa interfaz. R06 se precisa como evidencia visual parcial; falta abrir una ejecución o historial válido, revisar su DAG y capturarlo. No se reinició Spark durante esta revisión por tratarse de una auditoría de artefactos sobre una PC con memoria ajustada. [Detalle](REVISION_PREVIA_AL_INFORME.md).
""")
replace("docs/PRUEBAS_CARGA_Y_RECUPERACION.md", "Continúan diseño/comparación de infraestructura del paso 9 y entregables del paso 10", "El diseño/comparación de infraestructura del paso 9 está documentado; continúan entregables del paso 10")
append("docs/PRUEBAS_CARGA_Y_RECUPERACION.md", """
La revisión previa corrigió el ID de Actualizar y referencias de color de Grafana, conservando los registros del ensayo original. La nueva API 0.6.1 fue verificada mediante lecturas/validación y datos intactos; no se atribuye a esa construcción un nuevo ensayo de 2700 lecturas. Lógica transaccional, métricas y cuotas no cambiaron. [Revisión](REVISION_PREVIA_AL_INFORME.md).
""")
replace("docs/ARQUITECTURA.md", "## Integración local pendiente", "## Integración local y límites comprobados")
replace("docs/ARQUITECTURA.md", "API, interfaz, PostgreSQL, Kubernetes, Spark, Prometheus y Grafana se ejecutarán en esta única PC.", "API, interfaz, PostgreSQL, Kubernetes, Spark, Prometheus y Grafana se ejecutan en esta única PC con los modos secuenciales documentados.")
replace("docs/ARQUITECTURA.md", "Se usarán ensayos secuenciales y se medirá antes de elegir distribución/nodos;", "Los ensayos se ejecutan secuencialmente y Kubernetes tiene un nodo configurado;")
replace("docs/ARQUITECTURA.md", "La topología tendrá un solo host físico y una única fuente de datos de negocio.", "La topología tiene un solo host físico y una única fuente de datos de negocio.")
append("docs/ARQUITECTURA.md", """
La [revisión previa](REVISION_PREVIA_AL_INFORME.md) no añade componentes: corrige la asociación del botón Actualizar y la interpretación de indicadores del panel. Dos API actualizadas y datos intactos; se conservan los límites de recursos, el PostgreSQL único y el procesamiento por turnos. Capturas Grafana y auditoría visual del DAG Spark UI siguen pendientes.
""")
replace("docs/REQUISITOS_Y_RUBRICA.md", "inspección visual Grafana y entregables pendientes.", "inspección visual Grafana, auditoría/captura del DAG en Spark UI y entregables pendientes.")
replace("docs/REQUISITOS_Y_RUBRICA.md", "| R06 | Evidenciar ejecución, DAG y cómputo in-memory", "| R06 | Evidenciar ejecución, DAG en interfaz de telemetría y cómputo in-memory")
replace("docs/REQUISITOS_Y_RUBRICA.md", "Probado; interfaces técnicas no publicadas en el producto", "Ejecución/caché y datos del DAG probados; auditoría/captura del DAG en Spark UI pendiente")
replace("docs/REQUISITOS_Y_RUBRICA.md", "Inspección visual y entregables finales pendientes.", "Inspección visual Grafana/Spark UI y entregables finales pendientes.")
append("docs/REQUISITOS_Y_RUBRICA.md", """
## Resultado de revisión previa

[Auditoría y pendientes concretos](REVISION_PREVIA_AL_INFORME.md). La guía original fue contrastada en sus cuatro páginas; R06 requiere la interfaz de telemetría y R03 conserva cuotas parciales de almacenamiento/red. La API corregida y las diez consultas del panel respondieron, sin cambios de filas/secuencias. Es posible redactar con salvedades; no se declara cumplimiento íntegro, nota esperada ni entrega terminada.
""")
replace("docs/PLAN_DE_TRABAJO.md", "Capturas Docker y figuras guardadas; inspección visual Grafana pendiente.", "Capturas Docker y figuras guardadas; inspección visual Grafana y auditoría/captura del DAG Spark UI pendientes. [Revisión previa](REVISION_PREVIA_AL_INFORME.md): aplicación corregida y comprobaciones aprobadas, sin entrega final todavía.")
replace("docs/PLAN_DE_TRABAJO.md", "| 6 | Dataset, Spark y reportes | Hecho |", "| 6 | Dataset, Spark y reportes | Cálculo probado; evidencia Spark UI pendiente |")
replace("docs/PLAN_DE_TRABAJO.md", "faltan inspección visual Grafana y entregables finales;", "faltan inspección visual Grafana, auditoría/captura del DAG Spark UI, cuotas de almacenamiento/red y entregables finales;")
replace("docs/PLAN_DE_TRABAJO.md", "## Paso 10. Informe y sustentación", "## Antes del cierre del paso 10\n\n- [ ] Resolver las cuotas parciales de almacenamiento/red (R03), o declarar la brecha sin marcarla cumplida.\n- [ ] Completar inspección/capturas reales de Grafana.\n- [ ] Auditar y capturar el DAG en Spark UI o un historial válido de la ejecución (R06).\n- [ ] Conservar explícita la adaptación sin nube y su aceptación académica no confirmada.\n\nEl código puede alimentar el borrador; no presentar estos pendientes como resueltos. [Revisión previa](REVISION_PREVIA_AL_INFORME.md).\n\n## Paso 10. Informe y sustentación")
replace("README.md", "Inspección visual Grafana y entregables pendientes.", "Inspección visual Grafana/Spark UI, cuotas de almacenamiento/red y entregables pendientes. [Revisión previa y correcciones](docs/REVISION_PREVIA_AL_INFORME.md).")
append("scripts/README.md", """
## Diseño y revisión antes de entregar

- `calcular_diseno.py`: reproduce dimensionamiento, CAPEX/OPEX/TCO de 36 meses y sensibilidad desde parámetros y tarifas archivados; sin aprovisionamiento.
- `graficar_diseno.py`: cuatro figuras de propuesta/costos, en PNG/SVG; no capturas de infraestructura instalada.
- `revisar_preentrega.py`: comprueba servicio actual, identidad de recursos publicados, IDs/SVG, JavaScript, integridad/migraciones, fuentes/resultados Spark, registros de carga y consultas de los diez paneles. No añade datos válidos ni ejecuta carga/fallos/Spark. El resultado separa comprobaciones técnicas de preparación para entregar.

Los verificadores de etapas conservan sus alcances y algunos añaden datos o interrumpen servicios: no ejecutarlos como una batería indiscriminada antes de una demo. La [revisión previa](../docs/REVISION_PREVIA_AL_INFORME.md) identifica qué se volvió a comprobar y qué queda pendiente.
""")
append("docs/INDICE_INFORME.md", """
## Control antes de completar los documentos

Usar [Revisión previa](REVISION_PREVIA_AL_INFORME.md) para separar pruebas aprobadas de R03 parcial, inspección Grafana y DAG en Spark UI pendiente. Completar autores/fecha y ensayar la demostración. No insertar una captura de espera como medición, ni diagramas derivados como capturas de interfaces; identificar el corte de 35 matrículas frente a las 36 actuales.
""")
replace("docs/DECISIONES.md", "\n\n## Plantilla de nueva entrada", """
| D046 | 2026-12-07 | Corregir el identificador duplicado de Actualizar y actualizar la imagen interna a 0.6.1, conservando lógica de negocio y datos. | La auditoría encontró el símbolo SVG antes que el botón en querySelector; corrección reversible dentro de la revisión solicitada. | Código servido y dos réplicas comprobados; sin clic visual nuevo |
| D047 | 2026-12-07 | Ajustar indicadores Grafana de disponibilidad, réplicas y p95 a sus unidades y dejar explícita la ausencia de muestras. | Umbral genérico 80 y paleta no interpretaban esos estados. No añade alertas ni cambia la política de escalado. | Configuración aprovisionada y diez consultas comprobadas por API; inspección visual pendiente |
| D048 | 2026-12-07 | Permitir redacción con salvedades sin declarar entrega lista; precisar R06 con DAG en Spark UI pendiente y conservar R03/cloud parciales. | Revisión de la guía original y bloqueo del control visual. No generar todavía informe/diapositivas ni fabricar evidencias. | Revisión documentada; pendientes de cierre explícitos |

## Plantilla de nueva entrada""")
print("Documentos de estado alineados con la revisión previa.")

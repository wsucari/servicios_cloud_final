"""Actualización documental de la sesión 2026-12-07; conservar trazabilidad."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[2]


def replace(path, old, new):
    target = ROOT / path
    text = target.read_text(encoding="utf-8-sig")
    assert old in text, (path, old)
    target.write_text(text.replace(old, new), encoding="utf-8")


def append(path, text):
    target = ROOT / path
    target.write_text(target.read_text(encoding="utf-8-sig").rstrip() + "\n\n" + text.strip() + "\n", encoding="utf-8")


replace("README.md", "**Siguiente: paso 9, dimensionamiento/comparación.**", "**Paso 9 documentado:** [diseño físico](docs/DISENO_DATA_CENTER.md) y [comparación con nube a 36 meses](docs/COMPARACION_TECNICA_Y_ECONOMICA.md), con cálculos, precios y cuatro diagramas/figuras. **Siguiente: paso 10, informe y presentación.**")
replace("README.md", "| [Monitoreo](docs/MONITOREO_LOCAL.md)", "| [Diseño del data center](docs/DISENO_DATA_CENTER.md) | Carga, capacidad, red, UPS, climatización y redundancia propuestas. |\n| [Comparación física/cloud](docs/COMPARACION_TECNICA_Y_ECONOMICA.md) | TCO 36 meses, supuestos, fuentes y sensibilidad; sin desplegar nube. |\n| [Monitoreo](docs/MONITOREO_LOCAL.md)")
replace("docs/PLAN_DE_TRABAJO.md", "**Pasos 0 a 8 probados en su alcance; siguiente: paso 9, diseño/comparación de infraestructura.**", "**Pasos 0 a 8 probados en su alcance y paso 9 documental preparado; siguiente: paso 10, informe y presentación.** [Diseño físico](DISENO_DATA_CENTER.md) y [comparación](COMPARACION_TECNICA_Y_ECONOMICA.md) con cálculos a 36 meses, fuentes y cuatro figuras. El diseño empresarial no se ha implementado.")
replace("docs/PLAN_DE_TRABAJO.md", "| 9 | Diseño del data center y comparación | Pendiente | Cálculos físicos y comparación teórica con nube. |", "| 9 | Diseño del data center y comparación | Documentado y cálculos verificados | Carga, capacidad N+1, rack/red, energía/UPS/frío, TCO 36 meses y fuentes; sin compra ni despliegue. |")
replace("docs/PLAN_DE_TRABAJO.md", "faltan inspección visual Grafana, diseño/comparación empresarial y entregables", "faltan inspección visual Grafana y entregables finales; diseño/comparación empresarial documentados con supuestos y cotizaciones pendientes")
plan = ROOT / "docs/PLAN_DE_TRABAJO.md"
text = plan.read_text(encoding="utf-8")
start, end = text.index("## Paso 9."), text.index("## Paso 10.")
part = text[start:end].replace("- [ ]", "- [x]").replace("## Paso 9. Data center y comparación documental", "## Paso 9. Data center y comparación documental - preparado")
part = part.replace("Este paso produce documentos y cálculos:", "[Diseño](DISENO_DATA_CENTER.md), [comparación](COMPARACION_TECNICA_Y_ECONOMICA.md), [fuentes](FUENTES_DISENO.md) y [verificación](../evidencias/diseno/revision-final.json). TCO estimado 36 meses: físico USD 76 767.31; Azure USD 55 708.91. Quedan cotizaciones, autonomía UPS y pruebas empresariales para una eventual implementación; no son tareas de despliegue autorizadas. Este paso produce documentos y cálculos:")
plan.write_text(text[:start]+part+text[end:], encoding="utf-8")
replace("docs/REQUISITOS_Y_RUBRICA.md", "inspección visual Grafana, diseño/comparación y entregables pendientes.", "inspección visual Grafana y entregables pendientes. Paso 9 documental preparado con dimensionamiento, comparación y fuentes; infraestructura empresarial sin implementar.")
replace("docs/REQUISITOS_Y_RUBRICA.md", "Justificación conceptual y del laboratorio; sin servicios cloud contratados. | Adaptación conceptual pendiente", "[Comparación de modelos IaaS, objetos y contenedores autogestionados](COMPARACION_TECNICA_Y_ECONOMICA.md); sin servicios cloud contratados. | Justificación conceptual documentada; brecha de despliegue cloud conservada")
replace("docs/REQUISITOS_Y_RUBRICA.md", "Cálculos, supuestos, capacidades, equipos y esquema físico. | Pendiente", "[Diseño físico](DISENO_DATA_CENTER.md), [cálculos reproducibles](../datos/diseno/dimensionamiento.json), capacidad normal/N+1, rack/red y energía/UPS/frío; [revisión](../evidencias/diseno/revision-final.json). | Diseño documental preparado; cotizaciones y validación física pendientes")
replace("docs/REQUISITOS_Y_RUBRICA.md", "Matriz teórica con capacidades comparables, costos, periodo y fuentes; sin despliegue externo. | Pendiente", "[Matriz técnica y económica](COMPARACION_TECNICA_Y_ECONOMICA.md), [36 flujos y sensibilidad](../datos/diseno/comparacion.json), [fuentes/precios](FUENTES_DISENO.md); sin despliegue externo. | Comparación documental preparada; diferencias de dominio de fallo y estimaciones declaradas")
replace("docs/REQUISITOS_Y_RUBRICA.md", "Monitoreo, paneles y archivos completos del historial incorporados; inspección visual y entregables finales pendientes.", "Monitoreo, paneles y archivos completos del historial incorporados; diseño/comparación y fuentes versionados. Inspección visual y entregables finales pendientes.")
replace("docs/ESPECIFICACIONES.md", "4. Preparar diseño/comparación empresarial con fuentes y supuestos; carga/escalado/fallo ya cuentan con protocolo y resultados verificables.", "4. Integrar al informe el [diseño empresarial](DISENO_DATA_CENTER.md) y la [comparación a 36 meses](COMPARACION_TECNICA_Y_ECONOMICA.md), ya documentados; separar hipótesis, mediciones y precios. No se autoriza implementar ni comprar esa arquitectura.")
append("docs/ESPECIFICACIONES.md", """
## Escenario empresarial de referencia

El paso 9 prepara un escenario distinto del volumen real de la PC: media inicial 2 solicitudes/s, pico 50/s, crecimiento anual 30 %, tres nodos lógicos 8 vCPU/32 GiB y objetivos de disponibilidad/recuperación sujetos a validación. [Diseño](DISENO_DATA_CENTER.md), [comparación](COMPARACION_TECNICA_Y_ECONOMICA.md) y [fuentes](FUENTES_DISENO.md). Es análisis documental; no cambia las funciones ni los límites de la aplicación ejecutada, no integra INUDI real ni añade servidores al proyecto.
""")
replace("docs/ARQUITECTURA.md", "La comparación económica con nube será documental.", "La [comparación económica con nube](COMPARACION_TECNICA_Y_ECONOMICA.md) está preparada como análisis documental, sin despliegue.")
append("docs/ARQUITECTURA.md", """
## Diseño empresarial documental

[Infraestructura física](DISENO_DATA_CENTER.md): tres hosts con una VM Kubernetes 8 vCPU/32 GiB por host, tres API/PostgreSQL/control, dos Workers, almacenamiento en espejo, redes A/B y respaldo externo. Se pausa Spark al perder un host; la base requeriría replicación y elección de primario con exclusión del anterior. [Alternativa Azure](COMPARACION_TECNICA_Y_ECONOMICA.md): tres VM del mismo presupuesto lógico en tres zonas, discos independientes y Blob GRS. La separación geográfica es mayor que la de una sala: no se afirma equivalencia de dominios de fallo.

Las cuatro figuras están en [evidencias/diseno/figuras](../evidencias/diseno/figuras/). El único despliegue real sigue siendo esta PC, con PostgreSQL único y modos secuenciales; no se cambiaron sus réplicas, cuotas, red ni servicios por este diseño.
""")
append("docs/CONFIGURACION.md", """
## Cálculo documental del paso 9

Parámetros y presupuestos editables: [config/diseno/escenario.json](../config/diseno/escenario.json). Moneda USD, horizonte 36 meses, 730 h/mes, crecimiento 30 % anual, región de referencia East US. Tarifa eléctrica USD 0.18/kWh y costos por cotizar son hipótesis, no configuración activa del sistema.

```powershell
python -B scripts/calcular_diseno.py
python -B scripts/graficar_diseno.py
```

El primer comando solo lee archivos y genera JSON/tablas Markdown en `datos/diseno/`; no consulta cuentas ni aprovisiona recursos. Consume las respuestas públicas archivadas en `tmp/diseno/`. El segundo usa la misma dependencia Matplotlib fijada en `config/pruebas/requirements-graficos.txt` y genera cuatro PNG/SVG en `evidencias/diseno/figuras/`. No se instala software adicional ni se requieren credenciales cloud. [Fuentes](FUENTES_DISENO.md), [resultados](../datos/diseno/TABLAS.md).

Las capacidades, direcciones, puertos y equipos empresariales son propuestas; **no aplicarlos sobre Docker/Kubernetes local**. La configuración realmente ejecutada permanece en sus directorios anteriores. Para ampliar el horizonte de 36 meses se deben revisar crecimiento y reposiciones; el cálculo rechaza un periodo distinto sin esa revisión.
""")
append("docs/INDICE_INFORME.md", """
## Material disponible para la sección 3

[Diseño del data center](DISENO_DATA_CENTER.md), [comparación técnica y económica](COMPARACION_TECNICA_Y_ECONOMICA.md), [fuentes](FUENTES_DISENO.md), [tablas generadas](../datos/diseno/TABLAS.md) y [figuras](../evidencias/diseno/figuras/). Incorporar carga/crecimiento, reservas normales/degradadas, rack/red, energía/UPS/frío, CAPEX/OPEX a 36 meses, sensibilidad y límites. Diferenciar la propuesta empresarial de lo medido en la PC y no presentar compras, SLA o infraestructura cloud como ejecutados. El informe final y las diapositivas todavía no están generados.
""")
replace("docs/DECISIONES.md", "## Plantilla de nueva entrada", """| D043 | 2026-12-07 | Preparar diseño empresarial de tres hosts y comparación a 36 meses, solo documental; operación real continúa en esta PC. | Solicitud del paso 9; no comprar ni desplegar recursos. | Alcance documental confirmado; arquitectura empresarial propuesta sin implementar |
| D044 | 2026-12-07 | Usar Azure East US Linux PAYG como referencia, misma carga y presupuesto lógico; declarar diferencias entre núcleos/vCPU y sala/zonas. | API pública reproducible sin cuenta; proveedor elegido para análisis, no exigido por docente. | Comparación preparada; ninguna contratación autorizada |
| D045 | 2026-12-07 | Separar precios públicos de reservas por cotizar y fuentes descartadas; conservar JSON, cálculos y cuatro figuras PNG/SVG. | Trazabilidad y ausencia de cotización local completa; autonomía UPS y objetivos sujetos a validación. | Documentado; revisión numérica y visual registrada |

## Plantilla de nueva entrada""")

# Catálogo de fuentes con las URLs y límites declarados en el documento.
rows = []
for line in (ROOT / "docs/FUENTES_DISENO.md").read_text(encoding="utf-8").splitlines():
    if re.match(r"\| (F\d\d|S01) \|", line):
        cells = line.strip("|").split(" | ")
        rows.append({"id": cells[0].strip(), "consultado_fecha": "2026-12-07", "zona": "America/Lima",
                     "referencias": re.findall(r"\[([^\]]+)\]\(([^)]+)\)", cells[1]), "alcance": cells[2].strip()})
source_path = ROOT / "datos/diseno/fuentes.json"
catalog = json.loads(source_path.read_text(encoding="utf-8"))
catalog["fuentes"] = rows
source_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("Documentación actualizada; fuentes:", len(rows))

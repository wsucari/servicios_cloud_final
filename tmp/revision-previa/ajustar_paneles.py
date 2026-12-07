"""Corrección de indicadores del panel durante la revisión previa."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
path = root / "config/monitoreo/grafana/panel.json"
dashboard = json.loads(path.read_text(encoding="utf-8"))
(root / "tmp/revision-previa/panel-antes.json").write_text(json.dumps(dashboard, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
for panel in dashboard["panels"]:
    defaults = panel["fieldConfig"]["defaults"]
    defaults["noValue"] = "Sin muestras"
    if panel["id"] in (1, 2, 4):
        defaults["color"] = {"mode": "thresholds"}
        steps = {
            1: [{"color": "red", "value": None}, {"color": "green", "value": 1}],
            2: [{"color": "red", "value": None}, {"color": "yellow", "value": 1}, {"color": "green", "value": 2}],
            4: [{"color": "green", "value": None}, {"color": "yellow", "value": .8}, {"color": "red", "value": 1}],
        }
        defaults["thresholds"] = {"mode": "absolute", "steps": steps[panel["id"]]}
    if panel["id"] == 1:
        defaults.update(min=0, max=1)
        panel["description"] = "Última comprobación: 1 significa servicio disponible; 0, comprobación fallida. No representa un SLA mensual."
    if panel["id"] == 2:
        panel["description"] = "Objetivo normal: dos réplicas con recolección disponible. Tres pueden aparecer durante el ensayo de escalado."
    if panel["id"] == 4:
        panel["description"] = "p95 estimado por histograma en los últimos dos minutos. Referencia de 1 s; sin tráfico puede no haber una estimación."
    if panel["id"] == 5:
        panel["description"] = "Porcentaje de un núcleo de CPU. El límite por réplica es 0.4 CPU, equivalente al 40 % de un núcleo."
dashboard["version"] = 2
path.write_text(json.dumps(dashboard, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("Indicadores ajustados; proveedor de archivos actualiza cada 30 segundos.")

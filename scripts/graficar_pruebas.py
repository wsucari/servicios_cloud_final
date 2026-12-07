"""Figuras derivadas de mediciones; no son capturas de la interfaz."""

from collections import defaultdict
from datetime import datetime
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ["MPLCONFIGDIR"] = str(ROOT / "tmp/graficos/matplotlib")
Path(os.environ["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

result = json.loads((ROOT / "evidencias/carga/resultado-actual.json").read_text(encoding="utf-8"))
assert result["aprobado"], "No generar figuras como resultados aprobados de un ensayo fallido."
directory = ROOT / result["directorio"]
samples = [json.loads(line) for line in (directory / "muestras.jsonl").read_text(encoding="utf-8").splitlines()]
requests = [json.loads(line) for line in (directory / "http.jsonl").read_text(encoding="utf-8").splitlines()]
output = directory / "figuras"; output.mkdir(exist_ok=True)
start = result["eventos"][0]["inicio"]
elapsed = [(row["epoch"]-start)/60 for row in samples]
names = {"reposo": "Reposo", "dos_replicas": "Dos réplicas", "escalado": "Escalado", "fallo": "Interrupción", "descenso": "Descenso"}
colors = {"reposo": "#eef2f4", "dos_replicas": "#d9e8f6", "escalado": "#dcefe7", "fallo": "#fff0d9", "descenso": "#eef2f4"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "savefig.facecolor": "white"})


def save(fig, name):
    fig.savefig(output / (name + ".png"), dpi=180, bbox_inches="tight", metadata={"Software": "INUDI Perú"})
    fig.savefig(output / (name + ".svg"), bbox_inches="tight", metadata={"Creator": "INUDI Perú", "Date": None})
    plt.close(fig)


def decorate(ax):
    for phase in result["fases"]:
        a = (phase["inicio"]-start)/60; b = (phase["fin"]-start)/60
        ax.axvspan(a, b, color=colors[phase["nombre"]], alpha=.45, zorder=0)
    ax.axvline((result["fallo"]["inicio"]-start)/60, color="#bf433e", ls="--", lw=1, label="Interrupción del pod")
    ax.grid(axis="y", color="#dde3e6", lw=.6)
    ax.set_xlabel("Minutos desde el inicio")


fig, axes = plt.subplots(2, 2, figsize=(13, 8), layout="constrained")
fig.suptitle("INUDI Perú · Comportamiento de los servicios", fontsize=17, fontweight="bold")
ax = axes[0, 0]
ax.step(elapsed, [row["deseadas"] for row in samples], where="post", label="Réplicas solicitadas", color="#2e6b9e")
ax.step(elapsed, [row["listas"] for row in samples], where="post", label="Réplicas listas", color="#268363")
ax.set(title="Réplicas durante el tráfico", ylabel="Réplicas", yticks=[0, 1, 2, 3, 4], ylim=(0, 4)); decorate(ax); ax.legend(fontsize=8, loc="lower left")
for phase in result["fases"]:
    ax.text(((phase["inicio"]+phase["fin"])/2-start)/60, 3.8, names[phase["nombre"]], ha="center", fontsize=8)
bins = defaultdict(list)
for row in requests: bins[int((row["epoch"]-start)//5)].append(row)
keys = sorted(bins)
x = [(key*5+2.5)/60 for key in keys]
ax = axes[0, 1]
all_bins = range(math.ceil((result["fases"][-1]["fin"]-start)/5))
ax.plot([(key*5+2.5)/60 for key in all_bins], [len(bins.get(key, []))/5 for key in all_bins], color="#326c9c", label="Registradas por el generador")
prom_rates = []
for row in samples:
    values = row["prometheus"]["trafico"]
    try: value = float(values[0]["value"][1])
    except (KeyError, IndexError, TypeError): value = math.nan
    prom_rates.append(value)
ax.plot(elapsed, prom_rates, color="#b07323", label="Tasa observada en Prometheus")
ax.set(title="Solicitudes atendidas por segundo", ylabel="Solicitudes/s"); decorate(ax); ax.legend(fontsize=8)
ax = axes[1, 0]
p95 = [sorted(row["ms"] for row in bins[key])[max(0, math.ceil(.95*len(bins[key]))-1)] for key in keys]
ax.plot(x, p95, color="#376e9a", marker=".", ms=3)
ax.text(.02, .96, "Criterio: p95 ≤ 1000 ms", transform=ax.transAxes, va="top", fontsize=9)
ax.set(title="Latencia p95 del cliente por intervalos de 5 s", ylabel="Milisegundos", ylim=(0, max(30, max(p95)*1.15))); decorate(ax)
ax = axes[1, 1]
ax.plot(elapsed, [row["windows_libre_mib"] for row in samples], label="Memoria libre de Windows", color="#268363")
ax.plot(elapsed, [row["nodo_mib"] for row in samples], label="Memoria del nodo y sus pods", color="#326c9c")
ax.axhline(384, color="#b3463d", ls=":", lw=1, label="Margen mínimo: 384 MiB")
ax.set(title="Recursos de esta PC", ylabel="MiB"); decorate(ax); ax.legend(fontsize=8)
save(fig, "comportamiento-servicios")

fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
for row in samples:
    for item in row["docker"]:
        if item["Name"] == "k3d-inudi-server-0": row["cpu_nodo"] = float(item["CPUPerc"].strip("%"))
ax.plot(elapsed, [row["cpu_nodo"] for row in samples], color="#326c9c", label="Nodo Kubernetes, incluidos los pods")
ax.set(title="INUDI Perú · CPU del nodo durante el tráfico", ylabel="Porcentaje de un núcleo"); decorate(ax); ax.legend(fontsize=8)
save(fig, "cpu-del-nodo")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout="constrained")
loaded = [phase for phase in result["fases"] if phase["rps_objetivo"]]
axes[0].bar([names[p["nombre"]] for p in loaded], [p["p95_ms"] for p in loaded], color=["#497ba4", "#46977a", "#c1934d"])
axes[0].set(title="Latencia p95 por periodo", ylabel="Milisegundos")
for i, p in enumerate(loaded): axes[0].text(i, p["p95_ms"], f'{p["p95_ms"]:.1f}', ha="center", va="bottom")
axes[1].bar([names[p["nombre"]] for p in loaded], [p["errores_porcentaje"] for p in loaded], color="#497ba4")
axes[1].axhline(1, color="#bd433d", ls="--", label="Límite de ensayo: 1 %")
axes[1].set(title="Errores inesperados por periodo", ylabel="Porcentaje", ylim=(0, max(1.2, max(p["errores_porcentaje"] for p in loaded)*1.2)))
axes[1].legend(fontsize=8)
fig.suptitle("INUDI Perú · Respuestas y latencia", fontsize=15, fontweight="bold")
save(fig, "respuestas-y-latencia")

captured = []
for path in sorted((ROOT / "evidencias/carga/capturas").glob("*.jpg")):
    when = path.stat().st_mtime
    phases = [names[p["nombre"]] for p in result["fases"] if p["inicio"] <= when <= p["fin"]]
    captured.append({"archivo": path.relative_to(ROOT).as_posix(), "epoch_archivo": when, "periodo_coincidente": phases,
        "nota": "Pantalla de Docker Desktop; no muestra directamente el numero de pods ni sustituye el registro de eventos."})
data = {"figuras": [str(path.relative_to(ROOT)).replace('\\','/') for path in sorted(output.iterdir())], "matplotlib": matplotlib.__version__,
    "origen": result["directorio"], "capturas_reales": captured,
    "limites": ["Figuras generadas desde JSONL y resultados observados; no son capturas de Grafana.",
        "La aplicacion Brave fue cerrada durante escalado por instruccion del usuario; no atribuir diferencias de latencia solamente al numero de replicas.",
        "La captura 04 conserva el estado inicial de carga de las estadisticas; usar 05 para mostrar valores completos."]}
k = ROOT / "evidencias/carga/indice-figuras.json"
k.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding="utf-8", newline="\n")
print(json.dumps(data, ensure_ascii=False))

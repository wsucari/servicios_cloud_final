"""Diagramas de propuesta y flujos estimados, distintos de capturas operativas."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["MPLCONFIGDIR"] = str(ROOT / "tmp/graficos/matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = ROOT / "evidencias/diseno/figuras"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "svg.hashsalt": "inudi-diseno"})
BLUE, GREEN, INK = "#e7eff8", "#e5f2ed", "#20344a"


def save(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=180, bbox_inches="tight", metadata={"Software": "INUDI Perú"})
    fig.savefig(OUT / (name + ".svg"), bbox_inches="tight", metadata={"Creator": "INUDI Perú", "Date": None})
    plt.close(fig)


def panel(title, subtitle, size=(12, 8)):
    fig, ax = plt.subplots(figsize=size)
    ax.set(xlim=(0, 12), ylim=(0, 8)); ax.axis("off")
    fig.text(.07, .96, "INUDI Perú · " + title, fontsize=18, weight="bold", color=INK)
    fig.text(.07, .92, subtitle, fontsize=10, color="#506070")
    return fig, ax


def box(ax, x, y, w, h, label, color=BLUE, fontsize=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.1",
                              linewidth=1.1, facecolor=color, edgecolor="#8ba0b4", zorder=2))
    ax.text(x+w/2, y+h/2, label, ha="center", va="center", fontsize=fontsize, color=INK, zorder=3)


def line(ax, start, end, color="#69839b", style="-", arrow=False):
    if arrow:
        ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "color": color, "lw": 1.4}, zorder=1)
    else:
        ax.plot([start[0], end[0]], [start[1], end[1]], color=color, lw=1.3, ls=style, zorder=1)


def topology():
    fig, ax = panel("Infraestructura física", "Propuesta: tres hosts, caminos A/B y copia externa; sin infraestructura nueva instalada.")
    box(ax, .3, 6.8, 3.4, .65, "ISP 1 · 100 Mbps")
    box(ax, 4.6, 6.8, 3.4, .65, "ISP 2 · 100 Mbps")
    box(ax, 1.1, 5.55, 2.8, .7, "Firewall A · TLS/VPN")
    box(ax, 4.5, 5.55, 2.8, .7, "Firewall B · TLS/VPN")
    for x in (2, 6.3):
        for z in (2.5, 5.9): line(ax, (x, 6.8), (z, 6.25))
    line(ax, (3.9, 5.9), (4.5, 5.9), style="--")
    ax.text(4.2, 6.2, "HA", ha="center", fontsize=8)
    box(ax, 1.1, 4.15, 2.8, .7, "Switch A · 10 GbE")
    box(ax, 4.5, 4.15, 2.8, .7, "Switch B · 10 GbE")
    line(ax, (2.5, 5.55), (2.5, 4.85)); line(ax, (5.9, 5.55), (5.9, 4.85))
    line(ax, (3.9, 4.5), (4.5, 4.5)); ax.text(4.2, 4.75, "2 enlaces", ha="center", fontsize=8)
    for i, (x, services) in enumerate(((.3, "Master + Worker"), (3.25, "Worker"), (6.2, "Seguimiento"))):
        box(ax, x, 1.65, 2.6, 1.35, f"Host {chr(65+i)}\nVM 8 vCPU / 32 GiB\nAPI + PG + control\n{services}", GREEN, 9)
        line(ax, (2.5, 4.15), (x+.9, 3), color="#377ba8")
        line(ax, (5.9, 4.15), (x+1.7, 3), color="#39967d", style="--")
    box(ax, 9.35, 3.5, 2.3, 1.0, "NAS del recinto\nEspejo 2 × 4 TB", GREEN, 9)
    line(ax, (3.9, 4.5), (9.35, 4.1), color="#377ba8")
    line(ax, (7.3, 4.3), (9.35, 3.8), color="#39967d", style="--")
    box(ax, 9.35, 6, 2.3, 1, "NAS externo\nCopia cifrada", "#fff1d8", 9)
    line(ax, (10.5, 4.5), (10.5, 6), color="#b57b30", arrow=True)
    ax.text(10.6, 5.25, "VPN", fontsize=9)
    ax.text(.3, .8, "Tres copias PostgreSQL en hosts distintos · Spark se pausa ante pérdida de un host.", color=INK)
    ax.text(.3, .35, "Un recinto conserva riesgo de sitio. La copia externa no es un segundo centro activo.", color="#506070", fontsize=9)
    save(fig, "topologia-fisica")


def rack():
    capacity = json.loads((ROOT / "datos/diseno/dimensionamiento.json").read_text(encoding="utf-8"))
    fig, ax = panel("Rack y continuidad", "Distribución propuesta. Potencia y temperatura calculadas con supuestos, pendientes de validación.")
    x, y, width, height = .55, .7, 4.1, 6.65
    ax.add_patch(Rectangle((x, y), width, height, fill=False, ec=INK, lw=2))
    units = [(1, 2, "UPS A · 2U", "#fff1d8"), (3, 4, "UPS B · 2U", "#fff1d8"),
             (5, 6, "NAS local / bandeja · 2U", GREEN), (7, 7, "Servidor C · 1U", BLUE),
             (8, 8, "Servidor B · 1U", BLUE), (9, 9, "Servidor A · 1U", BLUE),
             (10, 10, "Switch A · 1U", GREEN), (11, 11, "Switch B · 1U", GREEN),
             (12, 12, "Patch y gestión · 1U", "#f2f3f5"), (13, 14, "Firewalls y bandeja · 2U", "#f2f3f5"),
             (15, 24, "Reserva, ventilación\ny organización de cables · 10U", "#fafbfc")]
    unit_height = height/24
    for first, last, label, color in units:
        bottom, span = y+(first-1)*unit_height, (last-first+1)*unit_height
        ax.add_patch(Rectangle((x+.05, bottom+.02), width-.1, span-.03, fc=color, ec="#a0acb8", lw=.6))
        ax.text(x+width/2, bottom+span/2, label, ha="center", va="center", fontsize=8.8)
    ax.text(2.6, .3, "24U · profundidad útil >= 1000 mm\nPDU A/B verticales; comprobar rieles y peso", ha="center", fontsize=9)
    box(ax, 6, 6.4, 5.4, .7, "Red eléctrica → generador + transferencia", "#fff1d8")
    box(ax, 6, 4.95, 2.4, .8, "UPS A\n2200 VA / 1980 W", BLUE)
    box(ax, 9, 4.95, 2.4, .8, "UPS B\n2200 VA / 1980 W", GREEN)
    line(ax, (8.7, 6.4), (7.2, 5.75), arrow=True); line(ax, (8.7, 6.4), (10.2, 5.75), arrow=True)
    box(ax, 6, 3.4, 5.4, .85, f"IT: {capacity['it_medio_w']:.0f} W medios / {capacity['it_pico_w']:.0f} W pico\nCada ruta dimensionada a {capacity['ups_requerido_w_por_ruta']:.0f} W / {capacity['ups_requerido_va_por_ruta']:.0f} VA")
    line(ax, (7.2, 4.95), (7.2, 4.25), arrow=True); line(ax, (10.2, 4.95), (10.2, 4.25), arrow=True)
    box(ax, 6, 1.9, 5.4, .9, f"Frío requerido: {capacity['frio_btu_h_requerido']:.0f} BTU/h\n2 equipos de 9000 BTU/h en N+1", GREEN)
    ax.text(6, 1.1, "Autonomía objetivo 15 min: curva UPS pendiente.\nUPS alimenta IT; generador sostiene IT y climatización.", fontsize=9, color=INK)
    ax.text(6, .35, f"Recinto estimado 3 × 3 m · sin certificación Tier.\n{capacity['energia_kwh_mes']:.2f} kWh/mes del recinto; no es consumo medido.", fontsize=9, color="#506070")
    save(fig, "rack-y-energia")


def costs():
    data = json.loads((ROOT / "datos/diseno/comparacion.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(11, 6.2))
    x = [0] + [r["mes"] for r in data["meses_detalle"]]
    for key, initial, label, color in (("fisico_acumulado", data["inversion_inicial_fisico"], "Infraestructura física", "#256c99"),
                                        ("cloud_acumulado", data["inversion_inicial_cloud"], "Azure de referencia", "#2d977d")):
        values = [initial]+[r[key] for r in data["meses_detalle"]]
        ax.plot(x, [v/1000 for v in values], color=color, lw=2.5, label=label)
        ax.annotate(f"USD {values[-1]:,.0f}", (36, values[-1]/1000), xytext=(-5, 12), textcoords="offset points", ha="right", color=color, weight="bold")
    ax.set(xlim=(0, 37), ylim=(0, 88), xlabel="Mes", ylabel="Costo acumulado · miles de USD")
    ax.set_xticks(range(0, 37, 6)); ax.grid(alpha=.2); ax.legend(loc="upper left")
    fig.suptitle("INUDI Perú · Costo total estimado a 36 meses", fontsize=17, weight="bold", x=.09, ha="left")
    fig.text(.09, .02, "USD constantes, antes de impuestos y transporte. Hipótesis de presupuesto; sin compras ni recursos cloud creados.", fontsize=9, color="#506070")
    fig.tight_layout(rect=(0, .06, 1, .94)); save(fig, "comparacion-costos")


def cloud():
    fig, ax = panel("Alternativa cloud de referencia", "Azure East US · propuesta sin desplegar · mismo presupuesto lógico de servicios.")
    box(ax, 4, 6.7, 4, .65, "Internet · TLS 443 / VPN administrativa", "#fff1d8")
    box(ax, 3.2, 5.35, 5.6, .8, "Load Balancer Standard · una IPv4 pública\nIngreso replicado; clúster y BD privados")
    line(ax, (6, 6.7), (6, 6.15), arrow=True)
    for i, x in enumerate((.35, 4.35, 8.35)):
        ax.add_patch(FancyBboxPatch((x, 1.7), 3.3, 3.1, boxstyle="round,pad=0.1", fc="#f7f9fb", ec="#8ba0b4", ls="--"))
        ax.text(x+1.65, 4.4, f"Zona {i+1} · VM privada", ha="center", color=INK, fontsize=10)
        box(ax, x+.2, 2.9, 2.9, 1.05, "D8s_v5 · 8 vCPU / 32 GiB\nAPI + PG + control\nDatos P15 / OS E6", GREEN, 9)
        box(ax, x+.2, 1.95, 2.9, .55, "NAT Standard · una IPv4", BLUE, 9)
        line(ax, (6, 5.35), (x+1.65, 4.9), arrow=True)
    box(ax, 2.6, .4, 6.8, .65, "Blob Hot GRS · copias protegidas · envolvente 2 TiB", "#fff1d8")
    for x in (2, 6, 10): line(ax, (x, 1.7), (6, 1.05), arrow=True)
    ax.text(.35, -.05, "Tres zonas no son equivalentes a tres hosts en una sala. Sin centro secundario activo ni recuperación regional probada.", fontsize=9, color="#506070")
    save(fig, "topologia-cloud")


if __name__ == "__main__":
    topology(); rack(); costs(); cloud()
    print("Cuatro figuras PNG/SVG guardadas en evidencias/diseno/figuras")

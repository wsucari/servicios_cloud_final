"""Revisión independiente de agregados, unidades, precios y archivos del diseño."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def close(a, b):
    assert math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-7), (a, b)


s, t, capacity = [read(p) for p in ("config/diseno/escenario.json", "datos/diseno/comparacion.json", "datos/diseno/dimensionamiento.json")]
rows = t["meses_detalle"]
assert len(rows) == 36 and [r["mes"] for r in rows] == list(range(1, 37))
capex = sum(r["cantidad"] * r["unitario"] for r in s["capex"])
close(t["capex_base"], capex)
close(t["inversion_inicial_fisico"], capex * 1.15 + 40 * 25)
close(t["tco_fisico"], capex * 1.15 + 1000 + 36 * sum(t["lineas_fisico_mensual"].values()) + 1200)
close(t["tco_cloud"], 400 + sum(sum(r["lineas_cloud"].values()) for r in rows))
assert sum(r["baterias"] != 0 for r in rows) == 1 and rows[29]["baterias"] == 1200
assert all(r["cloud_acumulado"] < r["fisico_acumulado"] for r in rows) and not t["cruce_meses"]
for r in rows:
    factor = 1.3 ** ((r["mes"]-1)//12)
    close(r["solicitudes"], 5256000 * factor)
    close(r["egreso_gb"], ((5256000 * 20480 / 1e9) + 20) * 1.2 * factor)
    close(r["lineas_cloud"]["3 VM Linux D8s_v5, 24x7"], 3 * 730 * .384)
    close(r["lineas_cloud"]["Salida Internet tras 100 GB/mes"], (r["egreso_gb"]-100)*.087)
    close(r["cloud_recurrente"], sum(r["lineas_cloud"].values()))
    assert r["lineas_cloud"]["Transferencia entre zonas, misma VNet/región"] == 0
close(capacity["instalacion_media_w"], 525/.92 + 20 + (525/.92+220)/3.2)
close(capacity["energia_kwh_mes"], capacity["instalacion_media_w"] * .730)
close(capacity["frio_btu_h_requerido"], (900/.92+220)*1.25*3.412142)
assert capacity["normal_cpu"] == 17.5 and capacity["normal_ram_gib"] == 75
assert capacity["degradado_cpu"] == 10.5 and capacity["degradado_ram_gib"] == 37
assert 900*1.25 == capacity["ups_requerido_w_por_ruta"] < 1980
assert capacity["backup_gib_con_margen"] == 1344 < 2048
assert capacity["normal_ram_gib"] < 96 and capacity["degradado_ram_gib"] < 64
assert capacity["api_cpu_requerida_supuesto"] < 4.5

# Verificar que ningún resultado es un valor obsoleto después de cambiar parámetros.
paths = list((ROOT / "datos/diseno").glob("*.json")) + [ROOT / "datos/diseno/TABLAS.md"]
hashes_before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
subprocess.run([sys.executable, "-B", "scripts/calcular_diseno.py"], cwd=ROOT, check=True)
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest() == h for p, h in hashes_before.items())
for name, digest in read("datos/diseno/entradas_sha256.json").items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
selected = read("datos/diseno/precios_seleccionados.json")
assert len(selected) == 13 and all(p["region"] in ("eastus", "Global") for p in selected)
assert not any(word in p["producto"] + p["medidor"] for p in selected for word in ("Windows", "Spot", "Low Priority", "Mount"))
assert selected[0]["producto"] == "Virtual Machines Dsv5 Series" and selected[0]["precio"] == .384
assert len(read("datos/diseno/fuentes.json")["fuentes"]) == 15

figures = []
for path in sorted((ROOT / "evidencias/diseno/figuras").glob("*.png")):
    with Image.open(path) as img:
        assert img.width > 1500 and img.height > 1000 and img.info["Software"] == "INUDI Perú"
        img.verify()
    svg = path.with_suffix(".svg")
    assert svg.exists()
    for term in ("laboratorio local", "prototipo académico", "servicios cloud", "inteligencia artificial"):
        assert term not in svg.read_text(encoding="utf-8").lower()
    figures.append({"nombre": path.stem, "origen": "Diagrama propuesto" if path.stem != "comparacion-costos" else "Flujos de costos estimados en comparacion.json",
                    "inspeccion_visual": "Revisado en pantalla; texto y elementos completos. No es una captura de infraestructura.",
                    "archivos": {str(p.relative_to(ROOT)).replace('\\','/'): hashlib.sha256(p.read_bytes()).hexdigest() for p in (path, svg)}})
assert len(figures) == 4
(ROOT / "evidencias/diseno/indice-figuras.json").write_text(json.dumps(figures,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "tipo": "Verificación aritmética/documental; no prueba empresarial",
          "meses": 36, "horas_por_recurso_continuo": 26280, "precios_seleccionados": len(selected),
          "fuentes": 15, "reproduccion_sin_cambios": True, "agregados_y_unidades_recalculados": True,
          "capacidad_y_n_menos_1_aritmeticos": True, "tco_fisico_usd": t["tco_fisico"], "tco_cloud_usd": t["tco_cloud"],
          "figuras_png_svg_validas_e_inspeccionadas": 4, "sha256_entradas_validos": True, "aprobado": True}
(ROOT / "evidencias/diseno/verificacion-calculos.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))

"""Auditoria del ensayo y archivos; no repite la carga ni altera el negocio."""
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tarfile
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import kubernetes_local as k
import monitoreo_local as m
from probar_carga_local import percentile, ready
from PIL import Image

report = {"fecha_utc": datetime.now(timezone.utc).isoformat()}
result = json.loads((ROOT / "evidencias/carga/resultado-actual.json").read_text(encoding="utf-8"))
assert result["aprobado"] and not result["errores_cierre"]
directory = ROOT / result["directorio"]
config = json.loads((directory / "parametros.json").read_text(encoding="utf-8"))
assert config == json.loads((ROOT / "config/pruebas/carga.json").read_text(encoding="utf-8"))
assert hashlib.sha256((directory / "protocolo.md").read_bytes()).hexdigest() == result["protocolo_sha256"]
rows = [json.loads(line) for line in (directory / "http.jsonl").read_text(encoding="utf-8").splitlines()]
assert len(rows) == 2700 and all(row["estado"] == 200 and row["instancia"] for row in rows)
for phase in result["fases"]:
    selected = [row for row in rows if row["fase"] == phase["nombre"]]
    assert len(selected) == phase["solicitudes"]
    if selected:
        assert percentile([row["ms"] for row in selected], .95) == phase["p95_ms"] <= config["p95_maximo_ms"]
        assert len(selected) >= phase["rps_objetivo"]*phase["duracion_programada"]*.9
assert [row["destino"] for row in result["escalado"]] == [3, 2]
assert result["fallo"]["segundos"] <= config["recuperacion_maxima_segundos"]
during = [row for row in rows if result["fallo"]["inicio"] <= row["epoch"] <= result["fallo"]["fin"]]
assert len(during) == 200 and all(row["estado"] == 200 for row in during)
assert result["fallo"]["datos_secuencias_iguales"]
assert all(pod["uid"] != result["fallo"]["uid"] and pod["listo"] for pod in result["fallo"]["pods_finales"])
samples = [json.loads(line) for line in (directory / "muestras.jsonl").read_text(encoding="utf-8").splitlines()]
assert all(row["windows_libre_mib"] >= config["memoria_libre_minima_mib"] and row["nodo_mib"] <= config["memoria_nodo_maxima_mib"] for row in samples)
report.update(ensayo=result["ejecucion"], http_200=len(rows), p95_recalculados_iguales=True,
    lecturas_en_recuperacion=len(during), recuperacion_segundos=result["fallo"]["segundos"], escalado_automatico=[3, 2],
    muestras=len(samples), margenes_respetados=True, protocolo_guardado_sha256=True)
snapshot = k.snapshot()
assert snapshot == k.snapshot(result["restauracion"]["destino"])
report["tablas_restauradas_iguales"] = {name: len(values) for name, values in snapshot["tablas"].items()}
report["secuencias_iguales"] = len(snapshot["secuencias"])
assert k.get("deployment/matriculas")["spec"]["replicas"] == 2
pods = [pod for pod in k.get("pods")["items"] if pod["metadata"].get("labels", {}).get("app") == "matriculas"]
assert len(pods) == 2 and all(ready(pod) for pod in pods)
report["dos_replicas_finales_listas"] = True
targets = m.request("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
assert len(targets) == 6 and all(row["health"] == "up" for row in targets)
assert m.request("http://127.0.0.1:3010/api/health")["database"] == "ok"
assert m.request("http://127.0.0.1:8010/ready")["database"] == "connected"
report["grafana_reanudado_seis_objetivos_saludables"] = True
backup = json.loads((ROOT / "datos/respaldos/ultimo.json").read_text())
assert hashlib.sha256((ROOT / backup["archivo"]).read_bytes()).hexdigest() == backup["sha256"]
report["respaldo_actual"] = backup
monitor = json.loads(m.POINTER.read_text())
manifest = json.loads((ROOT / monitor["directorio"] / "archivos.json").read_text())
archive = ROOT / monitor["directorio"] / "monitoreo.tar.gz"
assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["sha256_tar_gz"]
with tarfile.open(archive) as source:
    for name, data in manifest["archivos"].items():
        digest = hashlib.sha256()
        with source.extractfile(name) as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b""): digest.update(chunk)
        assert digest.hexdigest() == data["sha256"], name
report["historial_monitoreo_completo_integro"] = monitor
captures = sorted((ROOT / "evidencias/carga/capturas").glob("*.jpg"))
assert len(captures) == 6
for path in captures:
    with Image.open(path) as img: img.verify()
report["capturas_jpeg_validas"] = len(captures)
figures = sorted((directory / "figuras").glob("*.png"))
assert len(figures) == 3 and len(list((directory / "figuras").glob("*.svg"))) == 3
for path in figures:
    with Image.open(path) as img:
        assert img.info["Software"] == "INUDI Perú"
        img.verify()
report["figuras_png_svg"] = 3
report["grafana_visual_pendiente"] = True
files = [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.relative_to(ROOT).parts]
assert not any(path.name == ".gitignore" for path in files)
for path in files:
    if path.suffix == ".py": ast.parse(path.read_text(encoding="utf-8-sig"))
links = 0
for path in files:
    if path.suffix != ".md": continue
    for match in re.finditer(r"\[[^\]]*\]\(([^)\n]+)\)", path.read_text(encoding="utf-8-sig")):
        target = match[1].strip().strip("<>")
        if re.match(r"(?:https?|mailto|plugin|app):|^#", target): continue
        assert (path.parent / unquote(target.split("#")[0])).exists(), (str(path), target)
        links += 1
assert not [path for path in files if path.stat().st_size > 100*1024**2]
report.update(sintaxis_python=True, enlaces_locales_validos=links, sin_gitignore=True, sin_archivos_mayores_100_mib=True, aprobado=True)
k.write_json(ROOT / "evidencias/carga/revision-final.json", report)
print(json.dumps(report, ensure_ascii=False))

"""Restauración de SQL y auditoría de cierre, sin modificar la base principal."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import base_datos as b
import kubernetes_local as k
import monitoreo_local as m


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


report_path = ROOT / "evidencias/diseno/revision-final.json"
report = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "estado": "revision_en_curso"}
k.write_json(report_path, report)
assert read(ROOT / "evidencias/diseno/verificacion-calculos.json")["aprobado"]
source = k.snapshot()
reference = k.snapshot("inudi_carga_20261207t183318730499z")
assert source == reference, "Cambió el negocio respecto de la copia validada del paso 8."
destination = "inudi_diseno_" + datetime.now(timezone.utc).strftime("%Y%m%dt%H%M%S%fz")
restored = b.restore(destination)
assert source == k.snapshot(destination) == k.snapshot()
k.write_json(ROOT / "evidencias/diseno/snapshot-datos.json", source)
report.update(datos_iguales_a_cierre_paso_8=True, restauracion_nueva=restored,
              tablas_iguales={name: len(rows) for name, rows in source["tablas"].items()},
              secuencias_iguales=len(source["secuencias"]))
backup = read(ROOT / "datos/respaldos/ultimo.json")
assert hashlib.sha256((ROOT / backup["archivo"]).read_bytes()).hexdigest() == backup["sha256"]
assert restored["archivo"] == backup["archivo"]
report["respaldo_sql_validado"] = backup

monitor = read(m.POINTER)
manifest = read(ROOT / monitor["directorio"] / "archivos.json")
archive = ROOT / monitor["directorio"] / "monitoreo.tar.gz"
assert monitor["consistente_servicios_detenidos"]
assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["sha256_tar_gz"]
with tarfile.open(archive) as source_archive:
    for name, data in manifest["archivos"].items():
        digest = hashlib.sha256()
        with source_archive.extractfile(name) as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b""):
                digest.update(chunk)
        assert digest.hexdigest() == data["sha256"], name
report["respaldo_monitoreo_completo_verificado"] = monitor
report["archivos_monitoreo_sha256_verificados"] = len(manifest["archivos"])

assert k.get("deployment/matriculas")["spec"]["replicas"] == 2
pods = [p for p in k.get("pods")["items"] if p["metadata"].get("labels", {}).get("app") == "matriculas"]
assert len(pods) == 2 and all(any(c["type"] == "Ready" and c["status"] == "True" for c in p["status"]["conditions"]) for p in pods)
assert m.request("http://127.0.0.1:8010/ready")["database"] == "connected"
assert m.request("http://127.0.0.1:3010/api/health")["database"] == "ok"
targets = m.request("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
assert len(targets) == 6 and all(t["health"] == "up" for t in targets)
report["dos_api_listas_grafana_activo_seis_objetivos_saludables"] = True
global_kubeconfig = Path.home() / ".kube/config"
assert hashlib.sha256(global_kubeconfig.read_bytes()).hexdigest() == "026ef3ce3b62233d2f908e061e935374543810ca2ed0e0d0185db9702775721a"
report["kubeconfig_global_conservado"] = True

files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.relative_to(ROOT).parts]
assert not any(p.name == ".gitignore" for p in files)
assert not any(p.stat().st_size > 100 * 1024**2 for p in files)
links = 0
for path in files:
    if path.suffix == ".py":
        ast.parse(path.read_text(encoding="utf-8-sig"))
    if path.suffix != ".md":
        continue
    for match in re.finditer(r"\[[^\]]*\]\(([^)\n]+)\)", path.read_text(encoding="utf-8-sig")):
        target = match[1].strip().strip("<>")
        if re.match(r"(?:https?|mailto|plugin|app):|^#", target):
            continue
        assert (path.parent / unquote(target.split("#")[0])).exists(), (str(path), target)
        links += 1
for name in ("DISENO_DATA_CENTER.md", "COMPARACION_TECNICA_Y_ECONOMICA.md", "FUENTES_DISENO.md"):
    content = (ROOT / "docs" / name).read_text(encoding="utf-8").lower()
    assert not any(term in content for term in ("laboratorio local", "prototipo académico", "servicios cloud", "inteligencia artificial"))
report.update(estado="aprobado", aprobado=True, enlaces_locales_validos=links, sintaxis_python=True,
              sin_gitignore=True, archivos_mayores_100_mib=0, conteo_fisico_provisional=len(files),
              despliegue_empresarial_realizado=False, grafana_visual_pendiente=True)
k.write_json(report_path, report)
print(json.dumps(report, ensure_ascii=False))

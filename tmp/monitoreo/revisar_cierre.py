"""Revision final de archivos, servicios y copias; no cambia datos de negocio."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from time import monotonic, sleep
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import kubernetes_local as k
import monitoreo_local as m

report = {"fecha_utc": datetime.now(timezone.utc).isoformat()}
files = [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.relative_to(ROOT).parts]
assert not any(path.name == ".gitignore" for path in files)
for path in files:
    if path.suffix == ".py": ast.parse(path.read_text(encoding="utf-8-sig"))
subprocess.run(["node", "--check", "sistema/api/app/static/app.js"], cwd=ROOT, check=True)
report["sintaxis_python_javascript"] = True
links = 0
for path in files:
    if path.suffix != ".md": continue
    for match in re.finditer(r"\[[^\]]*\]\(([^)\n]+)\)", path.read_text(encoding="utf-8-sig")):
        target = match[1].strip().strip("<>")
        if re.match(r"(?:https?|mailto|plugin|app):|^#", target): continue
        assert (path.parent / unquote(target.split("#")[0])).exists(), (str(path), target)
        links += 1
report["enlaces_locales_validos"] = links
assert not re.search("Ã|Â|â€", (ROOT / "docs/PLAN_DE_TRABAJO.md").read_text(encoding="utf-8"))
archives = []
for manifest_path in [*(ROOT / "datos/respaldos/monitoreo").glob("*/archivos.json"),
    *(ROOT / "datos/recuperacion/monitoreo").rglob("archivos.json")]:
    manifest = json.loads(manifest_path.read_text())
    archive = manifest_path.parent / "monitoreo.tar.gz"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["sha256_tar_gz"]
    with tarfile.open(archive) as source:
        for name, expected in manifest["archivos"].items():
            checksum = hashlib.sha256()
            with source.extractfile(name) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""): checksum.update(chunk)
            assert checksum.hexdigest() == expected["sha256"], name
    archives.append(str(archive.relative_to(ROOT)))
report["archivos_comprimidos_integros"] = archives
backup = json.loads((ROOT / "datos/respaldos/ultimo.json").read_text())
assert hashlib.sha256((ROOT / backup["archivo"]).read_bytes()).hexdigest() == backup["sha256"]
report["respaldo_postgresql_actual"] = backup
snapshot = k.snapshot()
assert snapshot == k.snapshot("inudi_analitica_20261207t162536931468z")
report["tablas_negocio_iguales_copia_validada"] = {name: len(rows) for name, rows in snapshot["tablas"].items()}
report["secuencias_iguales"] = len(snapshot["secuencias"])
deadline = monotonic() + 35
while True:
    targets = m.request("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
    if len(targets) == 6 and all(target["health"] == "up" for target in targets): break
    if monotonic() >= deadline: raise AssertionError(targets)
    sleep(2)
report["objetivos_saludables"] = len(targets)
assert m.request("http://127.0.0.1:3010/api/health")["database"] == "ok"
assert m.request("http://127.0.0.1:8010/ready")["database"] == "connected"
dashboard = m.request("http://127.0.0.1:3010/api/dashboards/uid/inudi-servicios")["dashboard"]
assert len(dashboard["panels"]) == 10
assert not re.search(r"laboratorio|prototipo|servicios cloud|\bia\b", dashboard["title"], re.I)
report["paneles_aprovisionados"] = 10
report["cierre_reinicio_integrado"] = "Kubernetes preparado" in (ROOT / "evidencias/local/etapa-07-cierre-reinicio.txt").read_text(encoding="utf-8-sig")
actor = "system:serviceaccount:observabilidad:prometheus"
for verb, resource, allowed in [("list", "pods", True), ("get", "pods/proxy", True), ("list", "secrets", False), ("create", "pods", False)]:
    outcome = k.kubectl("auth", "can-i", verb, resource, "--as=" + actor, "-n", "inudi", check=False)
    assert (outcome.stdout.strip() == b"yes") == allowed
report["rbac_lectura_sin_secretos_ni_escritura"] = True
for path in files:
    if path.suffix.lower() in {".jsonl", ".json", ".env", ".yml", ".yaml", ".log", ".txt"}:
        assert b"eyJhbGci" not in path.read_bytes(), "Revisar credencial: " + str(path.relative_to(ROOT))
report["sin_token_kubernetes_en_archivos_host"] = True
report["sin_gitignore"] = True
report["revision_visual_realizada"] = False
report["limite_visual"] = "Control del navegador no disponible/detenido; API y consultas Grafana probadas, capturas pendientes."
report["archivos_mayores_100_mib"] = [str(path.relative_to(ROOT)) for path in files if path.stat().st_size > 100 * 1024**2]
assert not report["archivos_mayores_100_mib"]
report["aprobado_funcional_archivos"] = True
k.write_json(ROOT / "evidencias/monitoreo/revision-final.json", report)
print(json.dumps(report, ensure_ascii=False))

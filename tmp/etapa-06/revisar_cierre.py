"""Auditoria de cierre de esta sesion; conserva resultado sin modificar datos."""

import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import kubernetes_local as k

result = {"fecha_utc": datetime.now(timezone.utc).isoformat()}
files = [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.relative_to(ROOT).parts]
assert not [path for path in files if path.name == ".gitignore"]
for path in files:
    if path.suffix == ".py": ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
subprocess.run(["node", "--check", "sistema/api/app/static/app.js"], cwd=ROOT, check=True)
result["sintaxis_python_javascript"] = True
links = 0
for path in files:
    if path.suffix != ".md": continue
    for match in re.finditer(r"\[[^\]]*\]\(([^)\n]+)\)", path.read_text(encoding="utf-8-sig")):
        target = match[1].strip().strip("<>")
        if re.match(r"(?:https?|mailto|plugin|app):|^#", target): continue
        target = unquote(target.split("#")[0])
        assert (path.parent / target).exists(), (str(path.relative_to(ROOT)), target)
        links += 1
result["enlaces_locales_validos"] = links
snapshot = k.snapshot()
restoration = json.loads((ROOT / "evidencias/analitica/ejecucion-actual.json").read_text(encoding="utf-8"))
assert restoration["aprobado"]
assert snapshot == k.snapshot(restoration["restauracion"]["destino"])
for migration in snapshot["tablas"]["esquema_migraciones"]:
    path = ROOT / "infraestructura/local/postgres/migraciones" / migration["archivo"]
    assert hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest() == migration["sha256"]
result["migraciones_aplicadas_sha256"] = True
result["filas_actuales_y_copia_iguales"] = {name: len(rows) for name, rows in snapshot["tablas"].items()}
result["secuencias_iguales"] = len(snapshot["secuencias"])
pods = k.get("pods")["items"]
assert len(pods) == 2 and all(all(item["ready"] for item in pod["status"]["containerStatuses"]) for pod in pods)
result["dos_pods_listos"] = True
containers = json.loads(subprocess.check_output(["docker", "inspect", "inudi-local-api-1", "inudi-local-postgres-1",
    "inudi-analitica-driver-1", "inudi-analitica-master-1", "inudi-analitica-worker-1-1", "inudi-analitica-worker-2-1"], cwd=ROOT))
assert containers[1]["State"]["Running"] and not containers[0]["State"]["Running"]
assert all(not container["State"]["Running"] for container in containers[2:])
assert "inudi-local-postgres" in [mount.get("Name") for mount in containers[1]["Mounts"]]
result["principal_conservado_spark_y_api_compose_detenidos"] = True
kubeconfig = Path.home() / ".kube/config"
assert hashlib.sha256(kubeconfig.read_bytes()).hexdigest() == "026ef3ce3b62233d2f908e061e935374543810ca2ed0e0d0185db9702775721a"
result["kubeconfig_global_sin_cambios"] = True
backup = json.loads((ROOT / "datos/respaldos/ultimo.json").read_text())
assert hashlib.sha256((ROOT / backup["archivo"]).read_bytes()).hexdigest() == backup["sha256"]
result["respaldo_actual_sha256"] = backup
evidence = json.loads((ROOT / "evidencias/presentacion/revision-navegador.json").read_text())
assert all(not item["notasInternas"] and not item["desborde"] for item in evidence["comprobaciones"])
assert not evidence["erroresConsola"]
result["navegador_sin_notas_desborde_errores"] = True
directory = ROOT / restoration["ruta"]
execution = json.loads((directory / "salidas/ejecucion.json").read_text())
result["etapas_rest_por_estado"] = dict(Counter(item["status"] for item in execution["etapas"]))
assert result["etapas_rest_por_estado"] == {"COMPLETE": 68, "SKIPPED": 40}
result["sin_gitignore"] = True
result["archivos_mayores_100_mib"] = [str(path.relative_to(ROOT)) for path in files if path.stat().st_size > 100 * 1024**2]
assert not result["archivos_mayores_100_mib"]
result["aprobado"] = True
target = ROOT / "evidencias/analitica/revision-final.json"
target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False))

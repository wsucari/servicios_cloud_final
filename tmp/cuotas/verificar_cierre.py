"""Verifica los respaldos consistentes recién exportados y la salud del cierre."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import sqlite3
import sys
import tarfile
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import base_datos as b
import kubernetes_local as k
import monitoreo_local as m

OUT = ROOT / "evidencias/cuotas"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
source = k.snapshot()
assert source == read(ROOT / "evidencias/diseno/snapshot-datos.json")
assert read(OUT / "revision-sistema/revision.json")["comprobaciones_ok"]
destination = "inudi_cuotas_" + datetime.now(timezone.utc).strftime("%Y%m%dt%H%M%S%fz")
restored = b.restore(destination)
assert source == k.snapshot(destination) == k.snapshot()
backup = read(ROOT / "datos/respaldos/ultimo.json")
assert restored["sha256"] == hashlib.sha256((ROOT/backup["archivo"]).read_bytes()).hexdigest()
monitor = read(m.POINTER)
manifest = read(ROOT / monitor["directorio"] / "archivos.json")
archive = ROOT / monitor["directorio"] / "monitoreo.tar.gz"
assert monitor["consistente_servicios_detenidos"]
assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["sha256_tar_gz"]
target = ROOT / "tmp/cuotas/monitoreo-extraido"
target.mkdir(parents=True, exist_ok=True)
with tarfile.open(archive) as tar:
    for name, metadata in manifest["archivos"].items():
        with tar.extractfile(name) as stream:
            raw = stream.read()
        assert hashlib.sha256(raw).hexdigest() == metadata["sha256"], name
        base = PurePosixPath(name).name
        if base in ("grafana.db", "grafana.db-wal", "grafana.db-shm"):
            (target/base).write_bytes(raw)
with sqlite3.connect((target/"grafana.db").as_uri()+"?mode=ro", uri=True) as sql:
    value = sql.execute("SELECT data FROM dashboard WHERE uid = ?", ("inudi-servicios",)).fetchone()
    storage = "dashboard"
    if not value:
        # El esquema instalado guarda el panel en el almacén unificado de recursos.
        value = sql.execute('SELECT value FROM resource WHERE resource = ? AND name = ?',
                            ("dashboards", "inudi-servicios")).fetchone()
        storage = "resource.spec"
    assert value
    archived_dashboard = json.loads(value[0])
    if storage == "resource.spec":
        archived_dashboard = archived_dashboard["spec"]
wanted = read(ROOT/"config/monitoreo/grafana/panel.json")
assert archived_dashboard["panels"] == wanted["panels"]
assert m.request("http://127.0.0.1:3010/api/dashboards/uid/inudi-servicios")["dashboard"]["panels"] == wanted["panels"]
assert m.request("http://127.0.0.1:8010/ready")["database"] == "connected"
assert m.request("http://127.0.0.1:3010/api/health")["database"] == "ok"
deadline = monotonic()+45
while True:
    targets = m.request("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
    if len(targets) == 6 and all(t["health"] == "up" for t in targets): break
    assert monotonic() < deadline
    sleep(3)
deployment = k.get("deployment/matriculas")
assert deployment["spec"]["replicas"] == deployment["status"]["readyReplicas"] == 2
assert deployment["spec"]["template"]["spec"]["containers"][0]["image"] == "inudi-matriculas-api:0.6.1"
assert hashlib.sha256((Path.home()/".kube/config").read_bytes()).hexdigest() == "026ef3ce3b62233d2f908e061e935374543810ca2ed0e0d0185db9702775721a"
result = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "aprobado": True, "negocio_sin_cambios": True,
          "tablas_restauradas_iguales": {name:len(rows) for name,rows in source["tablas"].items()}, "secuencias_iguales": 4,
          "restauracion": restored, "respaldo_postgresql": backup, "respaldo_monitoreo": monitor,
          "archivos_monitoreo_sha256_verificados": len(manifest["archivos"]), "sqlite_respaldado_contiene_panel_actual": True,
          "almacen_dashboard_en_sqlite": storage,
          "dos_api_actualizadas_listas": True, "grafana_reanudado_seis_objetivos_saludables": True,
          "kubeconfig_global_conservado": True, "sin_despliegue_externo": True,
          "entrega_completa": False, "motivo": "Informe y diapositivas pendientes; adaptación exclusivamente local sin aceptación académica comprobada"}
k.write_json(OUT/"cierre.json", result)
print(json.dumps(result, ensure_ascii=False))

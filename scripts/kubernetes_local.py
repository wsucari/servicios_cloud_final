"""Kubernetes de laboratorio en esta PC; PostgreSQL sigue siendo el unico principal.

Usa kubectl dentro del nodo K3s: no modifica kubeconfig ni perfiles globales.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
import urllib.request

sys.dont_write_bytecode = True
import base_datos

ROOT = base_datos.ROOT
CONFIG = json.loads((ROOT / "config/kubernetes/local.json").read_text(encoding="utf-8"))
K3D = ROOT / "herramientas/k3d" / CONFIG["k3d_version"] / "k3d.exe"
NODE = CONFIG["node"]
EVIDENCE = ROOT / "evidencias/kubernetes"
EVIDENCE.mkdir(parents=True, exist_ok=True)
RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
TRACE = EVIDENCE / ("comandos-" + RUN_ID + ".jsonl")


def run(command, data=None, check=True, timeout=300):
    command = [str(value) for value in command]
    result = subprocess.run(command, cwd=ROOT, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    with TRACE.open("a", encoding="utf-8") as log:
        log.write(json.dumps({"fecha_utc": datetime.now(timezone.utc).isoformat(), "comando": command,
            "codigo": result.returncode, "stdout": result.stdout.decode("utf-8", errors="replace"),
            "stderr": result.stderr.decode("utf-8", errors="replace")}, ensure_ascii=False) + "\n")
    if check and result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-3500:])
    return result


def kubectl(*arguments, data=None, check=True, timeout=180):
    return run(["docker", "exec", "-i", NODE, "kubectl", *arguments], data=data, check=check, timeout=timeout)


def get(resource, namespace="inudi"):
    args = ["get", resource, "-o", "json"]
    if namespace:
        args.extend(["-n", namespace])
    return json.loads(kubectl(*args).stdout)


def sql(query, database=None):
    config = base_datos.settings()
    return base_datos.database_command("psql", "-X", "-At", "-v", "ON_ERROR_STOP=1", "-U", config["POSTGRES_USER"],
        "-d", database or config["POSTGRES_DB"], "-c", query).decode("utf-8").strip()


def snapshot(database=None):
    tables = {}
    for name in ("cursos", "alumnos", "matriculas", "esquema_migraciones", "analisis_ejecuciones"):
        order = "archivo" if name == "esquema_migraciones" else "id"
        tables[name] = json.loads(sql(f"SELECT COALESCE(json_agg(t ORDER BY {order}), '[]'::json)::text FROM {name} t", database))
    return {"tablas": tables, "secuencias": {name: sql("SELECT last_value, is_called FROM " + name, database)
        for name in ("cursos_id_seq", "alumnos_id_seq", "matriculas_id_seq", "analisis_ejecuciones_id_seq")}}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_state():
    import cuotas_local as q
    q.exportar_logs()
    state = get("deployments,replicasets,pods,services,endpointslices,networkpolicies,resourcequotas,secrets")
    write_json(EVIDENCE / ("estado-" + RUN_ID + ".json"), state)
    write_json(EVIDENCE / "estado-actual.json", state)
    (EVIDENCE / ("eventos-" + RUN_ID + ".txt")).write_bytes(kubectl("get", "events", "-n", "inudi", "--sort-by=.metadata.creationTimestamp").stdout)
    return state


def node_running():
    result = run(["docker", "inspect", NODE], check=False)
    return result.returncode == 0 and json.loads(result.stdout)[0]["State"]["Running"]


def start(rebuild=True):
    import cuotas_local as q
    q.preparar()
    assert hashlib.sha256(K3D.read_bytes()).hexdigest() == CONFIG["k3d_sha256"], "SHA-256 de k3d incorrecto."
    config = base_datos.settings()
    available = json.loads(run(["docker", "info", "--format", '{"memoria":{{.MemTotal}}}']).stdout)
    assert available["memoria"] >= 3.5 * 1024**3, "Este perfil requiere al menos 3.5 GiB visibles en Docker; no se cambia WSL automaticamente."
    empty = q.vacio("postgres")
    run([*base_datos.COMPOSE, "up", "-d", "--wait", "postgres"])
    if empty and base_datos.POINTER.exists():
        base_datos.restore(config["POSTGRES_DB"], replace=True)
    base_datos.backup()
    run([sys.executable, "-B", str(ROOT / "scripts/migrar_base_datos.py")])
    if rebuild:
        print("Construyendo API; se conservara PostgreSQL y se pausara la API Compose.", flush=True)
        run([*base_datos.COMPOSE, "build", "api"])
    else:
        run(["docker", "image", "inspect", CONFIG["api_image"]])
        print("Usando la imagen API ya preparada.", flush=True)
    run([*base_datos.COMPOSE, "stop", "api"])
    try:
        base_datos.backup()
        before = snapshot()
        write_json(EVIDENCE / ("datos-antes-inicio-" + RUN_ID + ".json"), before)
        clusters = json.loads(run([K3D, "cluster", "list", "-o", "json"]).stdout)
        if not any(cluster["name"] == CONFIG["cluster"] for cluster in clusters):
            logs = ROOT / "datos/logs/kubernetes"
            logs.mkdir(parents=True, exist_ok=True)
            print("Creando un nodo K3s limitado a 2.5 GiB; sin agentes ni ingress adicional.", flush=True)
            run([K3D, "cluster", "create", CONFIG["cluster"], "--servers", "1", "--agents", "0", "--no-rollback",
                "--image", CONFIG["k3s_image"], "--servers-memory", CONFIG["node_memory"],
                "--api-port", "127.0.0.1:" + str(CONFIG["api_port"]),
                "--port", f"127.0.0.1:{config['API_PORT']}:{CONFIG['node_port']}@server:0",
                "--kubeconfig-update-default=false", "--kubeconfig-switch-context=false",
                "--k3s-arg", "--disable=traefik,servicelb,metrics-server,local-storage,gateway-api-crd@server:0",
                "--k3s-arg", "--kubelet-arg=max-pods=30@server:0", "--timeout", "180s"], timeout=240)
        elif not node_running():
            run([K3D, "cluster", "start", CONFIG["cluster"]])
        run(["docker", "update", "--cpus", str(CONFIG["node_cpus"]), NODE])
        q.montar_nodo()
        run(["docker", "update", "--cpus", "0.25", "--memory", "64m", "--memory-swap", "128m", "--pids-limit", "64", "k3d-inudi-serverlb"])
        node = json.loads(run(["docker", "inspect", NODE]).stdout)[0]
        pg_id = run([*base_datos.COMPOSE, "ps", "--quiet", "postgres"]).stdout.decode().strip()
        pg = json.loads(run(["docker", "inspect", pg_id]).stdout)[0]
        private = next(name for name in pg["NetworkSettings"]["Networks"] if name.endswith("_datos"))
        if private not in node["NetworkSettings"]["Networks"]:
            run(["docker", "network", "connect", private, NODE])
        pg_ip = pg["NetworkSettings"]["Networks"][private]["IPAddress"]
        print("Importando la imagen local y aplicando dos replicas con cuotas y aislamiento.", flush=True)
        run([K3D, "image", "import", CONFIG["api_image"], "-c", CONFIG["cluster"]])
        run([K3D, "image", "import", q.CONFIG["imagen"], "-c", CONFIG["cluster"]])
        kubectl("apply", "-f", "-", data=(ROOT / "infraestructura/kubernetes/aplicacion.yaml").read_bytes())
        dynamic = {"apiVersion": "v1", "kind": "List", "items": [
            {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "postgres-desarrollo", "namespace": "inudi"},
                "type": "Opaque", "stringData": {key: config[key] for key in ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD")}},
            {"apiVersion": "discovery.k8s.io/v1", "kind": "EndpointSlice", "metadata": {"name": "postgres-local", "namespace": "inudi",
                "labels": {"kubernetes.io/service-name": "postgres", "endpointslice.kubernetes.io/managed-by": "inudi-local"}},
                "addressType": "IPv4", "ports": [{"name": "postgres", "protocol": "TCP", "port": 5432}],
                "endpoints": [{"addresses": [pg_ip], "conditions": {"ready": True}}]},
            {"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy", "metadata": {"name": "permitir-postgres", "namespace": "inudi"},
                "spec": {"podSelector": {"matchLabels": {"app": "matriculas"}}, "policyTypes": ["Egress"],
                    "egress": [{"to": [{"ipBlock": {"cidr": pg_ip + "/32"}}], "ports": [{"protocol": "TCP", "port": 5432}]}]}}
        ]}
        write_json(ROOT / "config/kubernetes/conexion-generada.json", dynamic)
        kubectl("apply", "-f", "-", data=json.dumps(dynamic).encode())
        image = json.loads(run(["docker", "image", "inspect", CONFIG["api_image"]]).stdout)[0]
        kubectl("patch", "deployment", "matriculas", "-n", "inudi", "--type=merge", "-p",
            json.dumps({"spec": {"template": {"metadata": {"annotations": {
                "inudi.local/image-id": image["Id"], "inudi.local/arranque-nodo": node["State"]["StartedAt"]}}}}}))
        kubectl("rollout", "status", "deployment/matriculas", "-n", "inudi", "--timeout=150s", timeout=180)
        deadline = monotonic() + 40
        while True:
            try:
                with urllib.request.urlopen("http://127.0.0.1:" + config["API_PORT"] + "/ready", timeout=5) as response:
                    assert json.load(response)["database"] == "connected"
                    assert response.headers.get("X-INUDI-Instancia", "").startswith("matriculas-")
                break
            except (OSError, AssertionError):
                if monotonic() >= deadline:
                    raise RuntimeError("Las sondas internas estan listas pero la entrada localhost no responde.") from None
                sleep(1)
        assert snapshot() == before, "El inicio modifico datos/secuencias de negocio."
        export_state()
        write_json(EVIDENCE / "inicio.json", {"fecha_utc": datetime.now(timezone.utc).isoformat(), "aprobado": True,
            "node": json.loads(run(["docker", "inspect", NODE]).stdout)[0], "version": get("nodes", namespace=None),
            "datos_principales_sin_cambios": True, "imagen_api_id": image["Id"]})
        print("Kubernetes preparado en http://127.0.0.1:" + config["API_PORT"] + "/", flush=True)
    except BaseException:
        # Conservar recursos del cluster; recuperar la entrada Compose si no pudo arrancar.
        run([K3D, "cluster", "stop", CONFIG["cluster"]], check=False)
        run([*base_datos.COMPOSE, "up", "-d", "--wait", "api"], check=False)
        raise
    if (ROOT / "config/monitoreo/local.env").exists():
        import monitoreo_local
        monitoreo_local.start()


def stop():
    if (ROOT / "config/monitoreo/local.env").exists():
        import monitoreo_local
        monitoreo_local.stop()
    base_datos.backup()
    if node_running():
        export_state()
        run([K3D, "cluster", "stop", CONFIG["cluster"]])
    print("Kubernetes detenido; PostgreSQL, SQL, logs y nodo conservados. Para Compose: scripts/iniciar-local.ps1")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("iniciar", "detener", "estado", "exportar", "kubectl"))
    parser.add_argument("--sin-reconstruir", action="store_true", help="Usar la imagen ya preparada; no ejecuta build")
    parser.add_argument("argumentos", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.accion == "iniciar" and args.argumentos:
        if args.argumentos == ["--sin-reconstruir"]:
            args.sin_reconstruir = True
        else:
            parser.error("Argumentos de inicio desconocidos")
    if args.accion == "iniciar": start(rebuild=not args.sin_reconstruir)
    elif args.accion == "detener": stop()
    elif args.accion == "estado":
        print(run([K3D, "cluster", "list"]).stdout.decode())
        if node_running(): print(kubectl("get", "pods", "-n", "inudi", "-o", "wide").stdout.decode())
    elif args.accion == "exportar":
        base_datos.backup(); export_state()
    else:
        result = kubectl(*args.argumentos, check=False)
        sys.stdout.buffer.write(result.stdout); sys.stderr.buffer.write(result.stderr)
        sys.exit(result.returncode)


if __name__ == "__main__":
    main()

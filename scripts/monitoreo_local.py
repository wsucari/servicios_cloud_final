"""Prometheus/Grafana con cuotas y respaldo consistente en el repositorio."""

import argparse
import base64
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
import urllib.request

sys.dont_write_bytecode = True
import kubernetes_local as k

ROOT = k.ROOT
ENV = ROOT / "config/monitoreo/local.env"
COMPOSE = ["docker", "compose", "--env-file", ENV, "-f", ROOT / "infraestructura/monitoreo/compose.yaml"]
POINTER = ROOT / "datos/respaldos/monitoreo/ultimo.json"


def settings():
    return dict(line.split("=", 1) for line in ENV.read_text().splitlines() if line and not line.startswith("#"))


def running():
    result = k.run([*COMPOSE, "ps", "--status", "running", "--quiet"], check=False)
    return result.returncode == 0 and bool(result.stdout.strip())


def request(url, data=None):
    with urllib.request.urlopen(url, data=data, timeout=20) as response:
        raw = response.read()
        return json.loads(raw) if raw.startswith((b"{", b"[")) else raw.decode()


def wait_ready(port, path, timeout=300):
    deadline = monotonic() + timeout
    while True:
        try:
            return request(f"http://127.0.0.1:{port}" + path)
        except (OSError, ValueError):
            if monotonic() >= deadline: raise RuntimeError("Servicio no disponible: " + str(port)) from None
            sleep(1)


def credentials(compose=COMPOSE):
    # No se escribe el token en archivos host, argumentos, trazas ni commits.
    command = ["docker", "exec", k.NODE, "kubectl", "get", "secret", "prometheus-lectura", "-n", "observabilidad",
        "-o", "jsonpath={.data.token}"]
    deadline = monotonic() + 30
    while True:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT)
        if result.returncode == 0 and result.stdout.strip(): break
        if monotonic() >= deadline: raise RuntimeError("No se genero la credencial de lectura Kubernetes.")
        sleep(1)
    token = base64.b64decode(result.stdout.strip())
    k.run([*compose, "exec", "-T", "prometheus", "sh", "-c", "umask 077; cat > /run/kubernetes/token"], data=token)


def configure():
    assert k.node_running(), "Iniciar primero Kubernetes con el script del proyecto."
    k.kubectl("apply", "-f", "-", data=(ROOT / "infraestructura/monitoreo/acceso-kubernetes.yaml").read_bytes())
    ca = k.kubectl("get", "configmap", "kube-root-ca.crt", "-n", "inudi", "-o", "json").stdout
    (ROOT / "config/monitoreo/kubernetes-ca.crt").write_text(json.loads(ca)["data"]["ca.crt"], encoding="utf-8", newline="\n")


def helper(action, directory, prometheus, grafana):
    identifier = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    mount = "/fuentes" if action == "exportar" else "/destinos"
    readonly = ",readonly" if action == "exportar" else ""
    return k.run(["docker", "run", "--name", "inudi-copia-metricas-" + identifier, "--network", "none",
        "--cpus", "0.5", "--memory", "128m", "--pids-limit", "40", "--user", "0:0",
        "--mount", "type=volume,source=" + prometheus + ",target=" + mount + "/prometheus,volume-subpath=data" + readonly,
        "--mount", "type=volume,source=" + grafana + ",target=" + mount + "/grafana,volume-subpath=data" + readonly,
        "-v", directory.as_posix() + ":/respaldo",
        "-v", (ROOT / "scripts/archivo_monitoreo.py").as_posix() + ":/archivo.py:ro",
        k.CONFIG["api_image"], "python", "-B", "/archivo.py", action, "/respaldo"], timeout=180)


def start():
    import cuotas_local as q
    q.preparar()
    configure()
    config = settings()
    # En un entorno sin volumen, restaurar el archivo portatil antes del primer arranque.
    empty = [q.vacio(role) for role in ("prometheus", "grafana")]
    if all(empty) and POINTER.exists():
        helper("restaurar", ROOT / json.loads(POINTER.read_text())["directorio"], config["PROMETHEUS_VOLUME"], config["GRAFANA_VOLUME"])
    elif any(empty) and not all(empty):
        raise RuntimeError("Solo un disco de monitoreo esta vacio; revisar sin sobrescribir datos.")
    k.run([*COMPOSE, "up", "-d"])
    credentials()
    wait_ready(config["PROMETHEUS_PORT"], "/-/ready")
    wait_ready(config["GRAFANA_PORT"], "/api/health")
    print("Seguimiento disponible en http://127.0.0.1:" + config["GRAFANA_PORT"] + "/d/inudi-servicios/inudi?kiosk", flush=True)


def restore_files(directory, prometheus, grafana):
    for name in (prometheus, grafana):
        assert k.run(["docker", "volume", "inspect", name], check=False).returncode != 0, "El destino ya existe: " + name
        k.run(["docker", "volume", "create", name])
        k.run(["docker", "run", "--name", "inudi-preparar-copia-"+name, "--network", "none", "--user", "0:0",
               "-v", name+":/destino", k.CONFIG["api_image"], "python", "-c", "import pathlib; pathlib.Path('/destino/data').mkdir()"])
    return helper("restaurar", directory, prometheus, grafana)


def export(resume=True):
    config = settings()
    if k.run(["docker", "volume", "inspect", config["PROMETHEUS_VOLUME"]], check=False).returncode != 0:
        return None
    was_running = running()
    identifier = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = ROOT / "datos/respaldos/monitoreo" / identifier
    directory.mkdir(parents=True)
    try:
        (directory / "contenedores.log").write_bytes(k.run([*COMPOSE, "logs", "--no-color"]).stdout)
        k.run([*COMPOSE, "stop"])
        copied = helper("exportar", directory, config["PROMETHEUS_VOLUME"], config["GRAFANA_VOLUME"])
        info = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "directorio": directory.relative_to(ROOT).as_posix(),
            "resultado": json.loads(copied.stdout), "consistente_servicios_detenidos": True}
        k.write_json(POINTER, info)
        print(json.dumps(info), flush=True)
        return info
    finally:
        if resume and was_running:
            start()


def stop():
    if running(): export(resume=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("iniciar", "detener", "exportar", "estado", "restaurar"))
    parser.add_argument("--directorio")
    parser.add_argument("--prometheus")
    parser.add_argument("--grafana")
    args = parser.parse_args()
    if args.accion == "iniciar": start()
    elif args.accion == "detener": stop()
    elif args.accion == "exportar": export()
    elif args.accion == "restaurar":
        assert args.directorio and args.prometheus and args.grafana
        print(restore_files(ROOT / args.directorio, args.prometheus, args.grafana).stdout.decode())
    else: print(k.run([*COMPOSE, "ps", "--all"]).stdout.decode())


if __name__ == "__main__": main()

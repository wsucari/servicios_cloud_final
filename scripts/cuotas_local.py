"""Discos de capacidad fija y red acotada para los servicios de esta PC."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT/"config/cuotas/local.json").read_text(encoding="utf-8"))
EVIDENCE = ROOT/"evidencias/cuotas"
RUN = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
TRACE = EVIDENCE/("comandos-"+RUN+".jsonl")


def run(args, check=True, timeout=180, data=None, binary=False):
    command = [str(x) for x in args]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, input=data, timeout=timeout)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    with TRACE.open("a", encoding="utf-8") as file:
        file.write(json.dumps({"comando": command, "codigo": result.returncode,
            "stdout": ({"bytes": len(result.stdout), "sha256": hashlib.sha256(result.stdout).hexdigest()} if binary else result.stdout.decode(errors="replace")), "stderr": result.stderr.decode(errors="replace")})+"\n")
    if check and result.returncode: raise RuntimeError(result.stderr.decode(errors="replace")[-2000:])
    return result


def helper(arguments, mounts=(), privileged=False, pid=None, timeout=180, entrypoint=None):
    name = "inudi-cuotas-tarea-"+datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    cmd = ["docker", "run", "--name", name, "--user", "0:0", "--network", "none", "--cpus", "0.5", "--memory", "128m", "--pids-limit", "50"]
    if privileged: cmd += ["--privileged"]
    if pid: cmd += ["--pid", pid]
    if entrypoint: cmd += ["--entrypoint", entrypoint]
    cmd += ["-v", str(ROOT/"config/cuotas")+":/config:ro",
            "-v", str(ROOT/"infraestructura/cuotas")+":/opt/cuotas:ro"]
    for source, target, readonly in mounts:
        cmd += ["-v", str(source)+":"+target+(":ro" if readonly else "")]
    return run([*cmd, CONFIG["imagen"], *arguments], timeout=timeout)


def preparar():
    (ROOT/"datos/respaldos/cuotas").mkdir(parents=True,exist_ok=True)
    if run(["docker", "image", "inspect", CONFIG["imagen"]], check=False).returncode:
        if run(["docker", "image", "inspect", "inudi-matriculas-api:0.6.1"], check=False).returncode:
            run(["docker", "build", "-t", "inudi-matriculas-api:0.6.1", "sistema/api"], timeout=300)
        run(["docker", "build", "-t", CONFIG["imagen"], "infraestructura/cuotas"], timeout=300)
    run(["docker", "volume", "create", CONFIG["imagenes_volumen"]])
    control = run(["docker", "inspect", CONFIG["control"]], check=False)
    if control.returncode == 0:
        # Un clon en otra carpeta del mismo motor no debe reutilizar a ciegas
        # un controlador que conserva bind mounts de la carpeta anterior.
        existing = json.loads(control.stdout)[0]
        def normalized_bind(source):
            source = source.replace("\\", "/").lower()
            prefix = "/run/desktop/mnt/host/"
            if source.startswith(prefix) and len(source) > len(prefix)+1:
                source = source[len(prefix)]+":"+source[len(prefix)+1:]
            return source.rstrip("/")
        for target, relative in (("/config", "config/cuotas"), ("/respaldos", "datos/respaldos/cuotas"), ("/opt/cuotas", "infraestructura/cuotas")):
            source = next((m["Source"] for m in existing["Mounts"] if m["Destination"] == target), "")
            if normalized_bind(source) != normalized_bind(str((ROOT/relative).resolve())):
                raise RuntimeError("El controlador de cuotas pertenece a otra carpeta. Conservar sus datos y usar un motor limpio o el checkout original: "+target)
    if control.returncode:
        run(["docker", "run", "-d", "--name", CONFIG["control"], "--user", "0:0", "--network", "none", "--pid", "host",
             "--privileged", "--cpus", "0.10", "--memory", "64m", "--pids-limit", "50", "--restart", "unless-stopped",
             "-v", "/var/run/docker.sock:/var/run/docker.sock:ro", "-v", CONFIG["imagenes_volumen"]+":/imagenes",
             "-v", str(ROOT/"config/cuotas")+":/config:ro",
             "-v", str(ROOT/"datos/respaldos/cuotas")+":/respaldos:ro",
             "-v", str(ROOT/"infraestructura/cuotas")+":/opt/cuotas:ro", CONFIG["imagen"], "vigilar"])
    elif not json.loads(control.stdout)[0]["State"]["Running"]:
        run(["docker", "start", CONFIG["control"]])
    deadline = monotonic()+80
    while True:
        ready = run(["docker", "exec", CONFIG["control"], "cat", "/imagenes/preparado.json"], check=False)
        control_info = json.loads(run(["docker", "inspect", CONFIG["control"]]).stdout)[0]
        if ready.returncode == 0 and json.loads(ready.stdout).get("listo") and json.loads(ready.stdout).get("inicio_control") == control_info["State"]["StartedAt"]: break
        if monotonic() >= deadline:
            logs = run(["docker", "logs", CONFIG["control"]], check=False)
            raise RuntimeError("No se prepararon discos: "+logs.stdout.decode(errors="replace")+logs.stderr.decode(errors="replace"))
        sleep(2)
    for role, value in CONFIG["roles"].items():
        vol = value["volumen"]
        if run(["docker", "volume", "inspect", vol], check=False).returncode:
            run(["docker", "volume", "create", "--driver", "local", "--opt", "type=ext4", "--opt", "device=/dev/loop"+str(value["loop"]),
                 "--opt", "o=rw,noatime,nodev,nosuid", vol])
        info = json.loads(run(["docker", "volume", "inspect", vol]).stdout)[0]
        assert info["Options"]["device"] == "/dev/loop"+str(value["loop"])
        helper(["marcar", role], [(vol,"/destino",False)])
    return CONFIG


def poblar(role, old_volume):
    assert role in CONFIG["roles"] and old_volume.startswith("inudi-")
    target = CONFIG["roles"][role]["volumen"]
    helper(["copiar"], [(old_volume,"/origen",True),(target,"/destino",False)])


def montar_nodo():
    node = "k3d-inudi-server-0"
    value = CONFIG["roles"]["api"]
    device = "/dev/loop"+str(value["loop"])
    run(["docker", "exec", node, "mkdir", "-p", "/var/inudi/cuotas/api"])
    if run(["docker", "exec", node, "test", "-b", device], check=False).returncode:
        run(["docker", "exec", node, "mknod", device, "b", "7", str(value["loop"])])
    present = run(["docker", "exec", node, "mountpoint", "-q", "/var/inudi/cuotas/api"], check=False)
    if present.returncode:
        run(["docker", "exec", node, "mount", "-t", "ext4", "-o", "rw,noatime,nodev,nosuid", device, "/var/inudi/cuotas/api"])
    marker = json.loads(run(["docker", "exec", node, "cat", "/var/inudi/cuotas/api/.inudi-cuota.json"]).stdout)
    assert marker["rol"] == "api" and marker["mib"] == 64
    # Evitar arranque automático sin pasar primero por montaje y verificación de cuotas.
    run(["docker", "update", "--restart=no", node, "k3d-inudi-serverlb"])


def exportar_logs():
    name="inudi-cuotas-logs-"+datetime.now(timezone.utc).strftime("%H%M%S%f")
    result = run(["docker","run","--name",name,"--network","none","--user","0:0","--cpus","0.5","--memory","64m",
        "-v",CONFIG["roles"]["api"]["volumen"]+":/origen:ro","--entrypoint","tar",CONFIG["imagen"],"-C","/origen/data","-cf","-","."],binary=True)
    import io, tarfile
    target = ROOT/"datos/logs/kubernetes"
    target.mkdir(parents=True,exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(result.stdout)) as archive:
        for member in archive:
            if not member.isfile(): continue
            name = Path(member.name).name
            assert name.endswith(".jsonl"), name
            (target/name).write_bytes(archive.extractfile(member).read())


def estado_red():
    result = run(["docker", "exec", CONFIG["control"], "cat", "/imagenes/red.json"])
    value = json.loads(result.stdout)
    (EVIDENCE/"red-actual.json").write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return value


def vacio(role):
    code = "import os; print('vacio' if not os.listdir('/destino/data') else 'datos')"
    result = helper(["-c", code], [(CONFIG["roles"][role]["volumen"],"/destino",True)], entrypoint="python")
    return result.stdout.strip() == b"vacio"


def stage_run(identifier):
    import re
    assert re.fullmatch(r"[0-9]{8}T[0-9]+Z", identifier)
    source = ROOT/"datos/analitica"/identifier
    code = "import pathlib,subprocess,sys; p=pathlib.Path('/destino/data')/sys.argv[1]; assert not p.exists(); p.mkdir(); subprocess.run(['cp','-a','/origen/.',str(p)],check=True); subprocess.run(['chown','-R','185:185',str(p)],check=True)"
    helper(["-c",code,identifier], [(source,"/origen",True),(CONFIG["roles"]["spark"]["volumen"],"/destino",False)], entrypoint="python")


def export_run(identifier):
    import io, re, tarfile
    assert re.fullmatch(r"[0-9]{8}T[0-9]+Z", identifier)
    name = "inudi-cuotas-salida-"+datetime.now(timezone.utc).strftime("%H%M%S%f")
    result = run(["docker","run","--name",name,"--network","none","--user","0:0","--cpus","0.5","--memory","128m",
                  "-v",CONFIG["roles"]["spark"]["volumen"]+":/origen:ro","--entrypoint","tar",CONFIG["imagen"],
                  "-C","/origen/data/"+identifier,"-cf","-","."], binary=True)
    target = (ROOT/"datos/analitica"/identifier).resolve()
    with tarfile.open(fileobj=io.BytesIO(result.stdout)) as archive:
        for member in archive:
            path = (target/member.name).resolve()
            assert path.is_relative_to(target) and not member.issym() and not member.islnk()
            if member.isdir(): path.mkdir(parents=True,exist_ok=True)
            elif member.isfile():
                path.parent.mkdir(parents=True,exist_ok=True)
                with archive.extractfile(member) as src, path.open("wb") as dst:
                    import shutil
                    shutil.copyfileobj(src,dst)


def respaldar():
    """Pausa escrituras, desmonta y comprime todas las imágenes; siempre reanuda."""
    import base_datos as b
    import kubernetes_local as k
    import monitoreo_local as m
    assert run(["docker","inspect",CONFIG["control"]],check=False).returncode == 0
    names = run(["docker","ps","--format","{{.Names}}"]).stdout.decode().splitlines()
    assert not any(n.startswith("inudi-analitica-") or n == "inudi-spark-historia" for n in names), "Detener analítica/historial antes del archivo completo"
    node = k.node_running()
    count = k.get("deployment/matriculas")["spec"]["replicas"] if node else 0
    monitor = m.running()
    pg = "inudi-local-postgres-1" in names
    api = "inudi-local-api-1" in names
    directory = ROOT/"datos/respaldos/cuotas"/RUN
    directory.mkdir(parents=True,exist_ok=False)
    try:
        b.backup()
        if node:
            k.kubectl("scale","deployment/matriculas","-n","inudi","--replicas=0")
            deadline=monotonic()+50
            while any(p["metadata"].get("labels",{}).get("app")=="matriculas" for p in k.get("pods")["items"]):
                if monotonic()>deadline: raise RuntimeError("No terminaron las API para respaldar discos")
                sleep(2)
            run(["docker","exec",k.NODE,"umount","/var/inudi/cuotas/api"])
        m.export(resume=False)
        run([*b.COMPOSE,"stop","api","postgres"])
        exportar_logs()
        # Docker desmonta los volúmenes locales al cerrar los contenedores.
        for role,value in CONFIG["roles"].items():
            command=["docker","exec",CONFIG["control"],"nsenter","-t","1","-m","--","findmnt","-rn","-S","/dev/loop"+str(value["loop"])]
            mounted=run(command,check=False)
            assert not mounted.stdout.strip(), "El disco sigue montado: "+role
        result=helper(["respaldar"],[(CONFIG["imagenes_volumen"],"/imagenes",True),(directory,"/respaldo",False)],timeout=240)
        pointer={"fecha_utc":datetime.now(timezone.utc).isoformat(),"directorio":directory.relative_to(ROOT).as_posix(),
                 "archivos":json.loads(result.stdout),"consistente_servicios_detenidos_y_discos_desmontados":True}
        (directory.parent/"ultimo.json").write_text(json.dumps(pointer,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(pointer,ensure_ascii=False))
        return pointer
    finally:
        if pg: run([*b.COMPOSE,"up","-d","--wait","postgres"])
        if node:
            montar_nodo()
            k.kubectl("scale","deployment/matriculas","-n","inudi","--replicas="+str(count))
            k.kubectl("rollout","status","deployment/matriculas","-n","inudi","--timeout=120s")
        elif api: run([*b.COMPOSE,"up","-d","--wait","api"])
        if monitor: m.start()
        estado_red()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("accion", choices=["preparar","estado","montar-nodo","poblar","respaldar"])
    parser.add_argument("--rol"); parser.add_argument("--origen")
    args = parser.parse_args()
    if args.accion == "preparar": preparar()
    elif args.accion == "montar-nodo": montar_nodo()
    elif args.accion == "poblar": poblar(args.rol,args.origen)
    elif args.accion == "respaldar": respaldar()
    else: print(json.dumps(estado_red(), ensure_ascii=False))


if __name__ == "__main__": main()

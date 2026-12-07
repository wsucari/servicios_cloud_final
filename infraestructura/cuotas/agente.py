"""Cuotas de los servicios INUDI dentro de Docker; nunca opera rutas Windows."""
import argparse
import gzip
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import time

CONFIG = json.loads(Path("/config/local.json").read_text())
IMAGE_ROOT = "/var/lib/docker/volumes/inudi-cuotas-imagenes/_data"


class Docker(http.client.HTTPConnection):
    def __init__(self): super().__init__("localhost", timeout=20)
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect("/var/run/docker.sock")


def docker_get(path):
    client = Docker(); client.request("GET", path); response = client.getresponse()
    data = response.read(); client.close()
    assert response.status == 200, (path, response.status)
    return json.loads(data)


def run(args, host=False, check=True):
    command = (["nsenter", "-t", "1", "-m", "--"] if host else []) + [str(x) for x in args]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and result.returncode:
        raise RuntimeError(str(command)+": "+result.stderr.decode(errors="replace")[-1200:])
    return result


def restore_image(source, image, item, size):
    """Restauración verificada y dispersa; publicar el destino solo al terminar."""
    assert not image.exists() and item["bytes_originales"] == size
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024**2),b""): digest.update(chunk)
    assert digest.hexdigest() == item["sha256_gz"]
    temporary = image.with_suffix(image.suffix+".restaurando")
    digest = hashlib.sha256(); total = 0
    with gzip.open(source,"rb") as raw, temporary.open("xb") as output:
        for chunk in iter(lambda:raw.read(1024**2),b""):
            total += len(chunk); assert total <= size
            digest.update(chunk)
            if chunk == bytes(len(chunk)): output.seek(len(chunk),1)
            else: output.write(chunk)
        output.truncate(total); output.flush(); os.fsync(output.fileno())
    assert total == size and digest.hexdigest() == item["sha256_original"]
    temporary.rename(image)


def prepare():
    assert os.getuid() == 0
    info = docker_get("/volumes/inudi-cuotas-imagenes")
    assert info["Mountpoint"] == IMAGE_ROOT
    for role, settings in CONFIG["roles"].items():
        assert role.isalpha() and 300 <= settings["loop"] <= 305
        image = Path("/imagenes") / (role+".ext4")
        size = settings["mib"]*1024**2
        if not image.exists():
            pointer=Path("/respaldos/ultimo.json")
            if pointer.exists():
                metadata=json.loads(pointer.read_text())
                directory=Path(metadata["directorio"]).name
                item=metadata["archivos"][role]
                source=Path("/respaldos")/directory/item["archivo"]
                assert source.resolve().is_relative_to(Path("/respaldos").resolve())
                restore_image(source, image, item, size)
            else:
                with image.open("xb") as file: file.truncate(size)
                run(["mkfs.ext4", "-F", "-m", "0", "-b", "4096", "-E", "lazy_itable_init=0,lazy_journal_init=0", "-L", "INUDI-"+role, image])
        assert image.stat().st_size == size, role
        device = "/dev/loop"+str(settings["loop"])
        if run(["test", "-b", device], host=True, check=False).returncode:
            run(["mknod", "-m", "600", device, "b", "7", str(settings["loop"])], host=True)
        current = run(["losetup", "-j", IMAGE_ROOT+"/"+image.name], host=True).stdout.decode()
        if current:
            assert current.startswith(device+":"), (role, current)
        else:
            occupied = run(["losetup", device], host=True, check=False)
            assert occupied.returncode != 0, "Dispositivo reservado ocupado; no se reutiliza: "+device
            run(["losetup", device, IMAGE_ROOT+"/"+image.name], host=True)
    started = docker_get("/containers/"+CONFIG["control"]+"/json")["State"]["StartedAt"]
    Path("/imagenes/preparado.json").write_text(json.dumps({"listo": True, "roles": CONFIG["roles"], "inicio_control": started}))


def mark(role):
    settings = CONFIG["roles"][role]
    target = Path("/destino")
    dev = target.stat().st_dev
    assert os.major(dev) == 7 and os.minor(dev) == settings["loop"], "El destino no es el disco acotado esperado"
    marker = target/".inudi-cuota.json"
    value = {"formato": 1, "rol": role, "mib": settings["mib"], "loop": settings["loop"]}
    if marker.exists(): assert json.loads(marker.read_text()) == value
    else: marker.write_text(json.dumps(value)+"\n")
    (target/"data").mkdir(exist_ok=True)
    os.chown(target/"data", settings["uid"], settings["gid"])
    print(json.dumps({"rol": role, "capacidad_bytes": os.statvfs(target).f_frsize*os.statvfs(target).f_blocks}))


def shape(pid, rates):
    prefix = ["nsenter", "-t", str(pid), "-n", "--"]
    links = json.loads(run(prefix+["ip", "-j", "link", "show"]).stdout)
    shaped = []
    for link in links:
        interface = link["ifname"].split("@")[0]
        if not interface.startswith("eth"): continue
        assert interface[3:].isdigit()
        ifb = "ifbq"+interface[3:]
        if run(prefix+["ip", "link", "show", ifb], check=False).returncode:
            run(prefix+["ip", "link", "add", ifb, "type", "ifb"])
        run(prefix+["ip", "link", "set", ifb, "up"])
        for name in (interface, ifb):
            run(prefix+["tc", "qdisc", "replace", "dev", name, "root", "tbf", "rate", str(rates)+"bit", "burst", "32768", "latency", "400ms"])
        run(prefix+["tc", "qdisc", "replace", "dev", interface, "handle", "ffff:", "ingress"])
        run(prefix+["tc", "filter", "del", "dev", interface, "parent", "ffff:", "pref", "10"], check=False)
        run(prefix+["tc", "filter", "add", "dev", interface, "parent", "ffff:", "protocol", "all", "pref", "10", "handle", "1", "matchall", "action", "mirred", "egress", "redirect", "dev", ifb])
        shaped.append({"interfaz": interface, "bps_por_sentido": rates,
                       "qdisc": json.loads(run(prefix+["tc", "-j", "-s", "qdisc", "show", "dev", interface]).stdout),
                       "ingreso_ifb": json.loads(run(prefix+["tc", "-j", "-s", "qdisc", "show", "dev", ifb]).stdout)})
    return shaped


def watch():
    prepare()
    seen = {}; status = {"discos_preparados": True, "contenedores": {}, "errores": [], "errores_activos": {}}
    while True:
        changed = False
        for item in docker_get("/containers/json"):
            names = [n.lstrip("/") for n in item["Names"]]
            wanted = [n for n in names if n in CONFIG["red"]]
            if not wanted: continue
            name = wanted[0]
            info = docker_get("/containers/"+item["Id"]+"/json")
            pid = info["State"]["Pid"]
            if not info["State"]["Running"] or pid <= 0: continue
            key = (item["Id"], pid, info["State"]["StartedAt"])
            if seen.get(name) == key: continue
            try:
                status["contenedores"][name] = {"pid": pid, "inicio": info["State"]["StartedAt"], "interfaces": shape(pid, CONFIG["red"][name])}
                seen[name] = key; changed = True
                status["errores_activos"].pop(name, None)
                print(json.dumps({"contenedor": name, "cuota_red_aplicada": True}), flush=True)
            except Exception as error:
                status["errores"].append({"contenedor": name, "error": str(error)})
                status["errores_activos"][name] = str(error)
                changed = True; print(str(error), flush=True)
        if changed or not Path("/imagenes/red.json").exists():
            temporary = Path("/imagenes/red.tmp")
            temporary.write_text(json.dumps(status, indent=2)); temporary.replace("/imagenes/red.json")
        time.sleep(CONFIG["intervalo_segundos"])


def copy_source():
    target = Path("/destino/data")
    assert (target.parent/".inudi-cuota.json").exists()
    assert not any(target.iterdir()), "El destino contiene datos: no se sobrescribe"
    run(["cp", "-a", "/origen/.", str(target)])
    os.sync()
    print(json.dumps({"copiado_conservando_origen": True}))


def backup():
    # El orquestador exige servicios detenidos y desmonta los volúmenes antes de entrar aquí.
    directory = Path("/respaldo"); directory.mkdir(exist_ok=True)
    records = {}
    for role, settings in CONFIG["roles"].items():
        source = Path("/imagenes")/(role+".ext4")
        output = directory/(role+".ext4.gz")
        digest = hashlib.sha256()
        with source.open("rb") as raw, output.open("wb") as dest:
            with gzip.GzipFile(filename="", mode="wb", compresslevel=1, fileobj=dest, mtime=0) as compressed:
                for chunk in iter(lambda: raw.read(1024**2), b""):
                    digest.update(chunk); compressed.write(chunk)
        records[role] = {"archivo": output.name, "bytes_originales": source.stat().st_size,
                         "sha256_original": digest.hexdigest(), "bytes_gz": output.stat().st_size,
                         "sha256_gz": hashlib.sha256(output.read_bytes()).hexdigest()}
    (directory/"archivos.json").write_text(json.dumps(records, indent=2)+"\n")
    print(json.dumps(records))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("accion", choices=["vigilar", "preparar", "marcar", "copiar", "respaldar"]); parser.add_argument("rol", nargs="?")
    args = parser.parse_args()
    if args.accion == "vigilar": watch()
    elif args.accion == "preparar": prepare()
    elif args.accion == "marcar": mark(args.rol)
    elif args.accion == "copiar": copy_source()
    else: backup()

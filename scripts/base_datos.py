"""Respaldos PostgreSQL portables mediante Compose; solo biblioteca estándar."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent
BACKUPS = ROOT / "datos" / "respaldos"
POINTER = BACKUPS / "ultimo.json"
COMPOSE = [
    "docker", "compose", "--env-file", str(ROOT / "config" / "local.env"),
    "-f", str(ROOT / "infraestructura" / "local" / "compose.yaml"),
]


def settings():
    values = {}
    for line in (ROOT / "config" / "local.env").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def database_command(*arguments, input_data=None):
    result = subprocess.run(
        [*COMPOSE, "exec", "-T", "postgres", *arguments],
        cwd=ROOT, input=input_data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace").strip())
    return result.stdout


def write_backup():
    config = settings()
    content = database_command(
        "pg_dump", "-U", config["POSTGRES_USER"], "-d", config["POSTGRES_DB"],
        "--format=plain", "--no-owner", "--no-privileges", "--clean", "--if-exists",
    )
    if not content or b"PostgreSQL database dump complete" not in content:
        raise RuntimeError("El volcado no contiene el indicador de finalizacion esperado.")
    BACKUPS.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc)
    file_path = BACKUPS / ("inudi-" + timestamp.strftime("%Y%m%dT%H%M%S%fZ") + ".sql")
    file_path.write_bytes(content)
    metadata = {
        "formato": 1,
        "fecha_utc": timestamp.isoformat(),
        "archivo": file_path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(content).hexdigest(),
        "bytes": len(content),
        "base_origen": config["POSTGRES_DB"],
        "motor": database_command("psql", "--version").decode("utf-8").strip(),
    }
    POINTER.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False))
    return metadata


def backup():
    containers = subprocess.run(
        [*COMPOSE, "ps", "--all", "--quiet", "postgres"], cwd=ROOT,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if containers.returncode:
        raise RuntimeError("No se pudo consultar Docker. Inicia Docker Desktop antes de sincronizar.")
    container_id = containers.stdout.decode("utf-8").strip()
    if not container_id:
        raise RuntimeError("No existe el contenedor local de PostgreSQL. Ejecuta iniciar-local.ps1.")
    state = subprocess.run(
        ["docker", "inspect", "--format", "{{.State.Running}}", container_id],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    ).stdout.decode("utf-8").strip()
    started_for_backup = state != "true"
    if started_for_backup:
        subprocess.run([*COMPOSE, "start", "--wait", "postgres"], cwd=ROOT, check=True)
    try:
        return write_backup()
    finally:
        if started_for_backup:
            subprocess.run([*COMPOSE, "stop", "postgres"], cwd=ROOT, check=True)


def restore(destination, replace=False):
    if not re.fullmatch(r"inudi_[a-z0-9_]+", destination):
        raise ValueError("La base destino debe comenzar con inudi_ y usar letras minusculas, numeros o guiones bajos.")
    config = settings()
    metadata = json.loads(POINTER.read_text(encoding="utf-8"))
    file_path = (ROOT / metadata["archivo"]).resolve()
    if not file_path.is_relative_to(BACKUPS.resolve()):
        raise ValueError("El archivo del respaldo debe estar dentro de datos/respaldos.")
    content = file_path.read_bytes()
    if hashlib.sha256(content).hexdigest() != metadata["sha256"]:
        raise ValueError("La huella del respaldo no coincide. No se restauraron datos.")
    if destination == config["POSTGRES_DB"] and not replace:
        raise ValueError("Para restaurar la base de la aplicacion debes indicar --reemplazar expresamente.")
    exists = database_command(
        "psql", "-X", "-At", "-U", config["POSTGRES_USER"], "-d", "postgres",
        "-c", "SELECT EXISTS (SELECT 1 FROM pg_database WHERE datname = '" + destination + "')",
    ).decode("utf-8").strip() == "t"
    if exists and not replace:
        raise ValueError("La base destino ya existe. Usa otro nombre o indica --reemplazar expresamente.")
    if not exists:
        database_command("createdb", "-U", config["POSTGRES_USER"], destination)
    # El volcado contiene DROP/CREATE de objetos y se aplica en una transaccion:
    # si falla, PostgreSQL conserva los datos anteriores; no se elimina la base.
    database_command(
        "psql", "-X", "-v", "ON_ERROR_STOP=1", "--single-transaction",
        "-U", config["POSTGRES_USER"], "-d", destination, input_data=content,
    )
    return {"destino": destination, "archivo": metadata["archivo"], "sha256": metadata["sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("respaldar")
    restore_parser = commands.add_parser("restaurar")
    restore_parser.add_argument("--destino", default="inudi_recuperacion")
    restore_parser.add_argument("--reemplazar", action="store_true")
    args = parser.parse_args()
    if args.command == "respaldar":
        backup()
    else:
        print(json.dumps(restore(args.destino, args.reemplazar), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print("Error de respaldo/restauracion: " + str(error), file=sys.stderr)
        sys.exit(1)

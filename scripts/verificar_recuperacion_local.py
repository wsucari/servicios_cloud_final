"""Recupera una copia en contenedores/volumen nuevos, sin reemplazar el entorno principal.

Requiere el sistema principal iniciado. Lo pausa durante el ensayo y lo reinicia
al finalizar. Conserva SQL, datos de prueba, logs, contenedores y volumen de la copia.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
from time import perf_counter
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
import base_datos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puerto", type=int, default=8011)
    args = parser.parse_args()
    config = base_datos.settings()
    if not 1024 <= args.puerto <= 65535 or args.puerto == int(config["API_PORT"]):
        raise ValueError("Elige un puerto local distinto del principal, entre 1024 y 65535.")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", args.puerto))

    run_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    root = base_datos.ROOT
    directory = root / "datos/recuperacion" / run_id
    directory.mkdir(parents=True)
    (directory / "logs").mkdir()
    evidence_dir = root / "evidencias/local"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    evidence = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "ejecucion": run_id,
        "aprobado": False, "limite": "Ensayo manual en una sola PC con Docker instalado e imagenes/cache disponibles; no es reinstalacion de Windows/Docker, tolerancia al fallo fisico ni recuperacion automatica."}

    def save(name, value):
        (directory / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def run(command, data=None, check=True):
        result = subprocess.run(command, cwd=root, input=data, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=180)
        with (directory / "comandos.jsonl").open("a", encoding="utf-8") as log:
            log.write(json.dumps({"fecha_utc": datetime.now(timezone.utc).isoformat(), "comando": command,
                "codigo": result.returncode, "stdout": result.stdout.decode("utf-8", errors="replace"),
                "stderr": result.stderr.decode("utf-8", errors="replace")}, ensure_ascii=False) + "\n")
        if check and result.returncode:
            raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-2500:])
        return result

    origin = base_datos.COMPOSE
    project = "inudi-recuperacion-" + run_id
    volume = project + "-postgres"
    env_file = directory / "recuperacion.env"
    recovered_compose = ["docker", "compose", "--env-file", str(env_file), "-p", project,
        "-f", str(root / "infraestructura/recuperacion/compose.yaml")]
    values = {**config, "COMPOSE_PROJECT_NAME": project, "RECUPERACION_PUERTO": str(args.puerto),
        "RECUPERACION_VOLUMEN": volume, "RECUPERACION_LOGS": "../../" + (directory / "logs").relative_to(root).as_posix()}
    env_file.write_text("# Credenciales ficticias de la copia local; se conserva este archivo.\n" +
        "\n".join(key + "=" + value for key, value in values.items()) + "\n", encoding="utf-8")
    evidence.update(proyecto_copia=project, volumen_copia=volume, puerto_copia=args.puerto,
        archivos=directory.relative_to(root).as_posix())

    def inspect_service(compose, service):
        container = run([*compose, "ps", "--all", "--quiet", service]).stdout.decode().strip()
        if not container:
            raise RuntimeError("No existe el servicio: " + service)
        return json.loads(run(["docker", "inspect", container]).stdout)[0]

    def sql(compose, query):
        return run([*compose, "exec", "-T", "postgres", "psql", "-X", "-At", "-v", "ON_ERROR_STOP=1",
            "-U", config["POSTGRES_USER"], "-d", config["POSTGRES_DB"], "-c", query]).stdout.decode("utf-8").strip()

    def snapshot(compose):
        tables = {}
        for name in ("cursos", "alumnos", "matriculas", "esquema_migraciones", "analisis_ejecuciones"):
            order = "archivo" if name == "esquema_migraciones" else "id"
            tables[name] = json.loads(sql(compose, f"SELECT COALESCE(json_agg(t ORDER BY {order}), '[]'::json)::text FROM {name} t"))
        sequences = {name: sql(compose, f"SELECT last_value, is_called FROM {name}")
            for name in ("cursos_id_seq", "alumnos_id_seq", "matriculas_id_seq", "analisis_ejecuciones_id_seq")}
        return {"tablas": tables, "secuencias": sequences}

    def http(port, path, payload=None, expected=200):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(f"http://127.0.0.1:{port}" + path, data=data,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                status, body = response.status, response.read()
        except urllib.error.HTTPError as error:
            status, body = error.code, error.read()
        assert status == expected, (path, status, expected, body[:300])
        return json.loads(body) if body.startswith((b"{", b"[")) else body.decode("utf-8")

    paused = False
    copy_started = False
    copy_restored = False
    original_snapshot = None
    error = None
    try:
        original_pg = inspect_service(origin, "postgres")
        original_api = inspect_service(origin, "api")
        assert original_pg["State"]["Running"] and original_api["State"]["Running"], "Inicia el sistema principal antes del ensayo."
        original_volume = next(mount["Name"] for mount in original_pg["Mounts"] if mount["Destination"] == "/var/lib/postgresql/data")
        evidence["volumen_principal"] = original_volume
        assert volume != original_volume
        assert not run(["docker", "volume", "ls", "--filter", "name=" + volume, "--format", "{{.Name}}"]).stdout.strip(), "El volumen de copia debe ser nuevo."

        # Comprobacion real de conectividad, no solo inspeccion de YAML.
        pg_networks = original_pg["NetworkSettings"]["Networks"]
        api_networks = original_api["NetworkSettings"]["Networks"]
        private = next(name for name in pg_networks if name.endswith("_datos"))
        entry = next(name for name in api_networks if name.endswith("_entrada"))
        assert private in api_networks and entry not in pg_networks
        assert json.loads(run(["docker", "network", "inspect", private]).stdout)[0]["Internal"]
        assert not any(original_pg["NetworkSettings"]["Ports"].values()), "PostgreSQL no debe publicar puertos."
        assert original_api["HostConfig"]["PortBindings"]["8000/tcp"][0]["HostIp"] == "127.0.0.1"
        positive = run([*origin, "exec", "-T", "api", "python", "-c",
            "import socket; print(socket.gethostbyname('postgres')); socket.create_connection(('postgres',5432),3).close()"])
        private_ip = pg_networks[private]["IPAddress"]
        probe_code = """import json, socket
result = {}
try:
    socket.gethostbyname('postgres'); result['dns_bloqueado'] = False
except socket.gaierror:
    result['dns_bloqueado'] = True
try:
    socket.create_connection((IP,5432),2).close(); result['tcp_bloqueado'] = False
except OSError:
    result['tcp_bloqueado'] = True
print(json.dumps(result))
assert all(result.values()), result
""".replace("IP", repr(private_ip))
        probe_name = "inudi-red-" + run_id
        probe = run(["docker", "run", "--name", probe_name, "--network", entry, "--memory", "64m",
            "--cpus", "0.25", "--pids-limit", "32", "--read-only", "--entrypoint", "python",
            original_api["Config"]["Image"], "-c", probe_code])
        evidence["red"] = {"dns_tcp_api_postgres": positive.returncode == 0, "datos_internal": True,
            "postgres_sin_puerto_host": True, "api_solo_loopback": True,
            "desde_solo_entrada": json.loads(probe.stdout), "contenedor_sonda_conservado": probe_name}
        print("Red verificada: API accede a PostgreSQL; entrada aislada sin acceso a la base.", flush=True)

        paused = True
        run([*origin, "stop", "api"])
        backup = base_datos.backup()
        evidence["respaldo_origen"] = backup
        backup_path = (root / backup["archivo"]).resolve()
        assert backup_path.is_relative_to(base_datos.BACKUPS.resolve())
        content = backup_path.read_bytes()
        assert hashlib.sha256(content).hexdigest() == backup["sha256"]
        original_snapshot = snapshot(origin)
        save("snapshot-origen.json", original_snapshot)
        run([*origin, "stop", "postgres"])
        start = perf_counter()
        copy_started = True
        print("Principal pausado; creando PostgreSQL en un volumen nuevo y restaurando SQL.", flush=True)
        run([*recovered_compose, "up", "-d", "--wait", "postgres"])
        recovered_pg = inspect_service(recovered_compose, "postgres")
        assert next(m["Name"] for m in recovered_pg["Mounts"] if m["Type"] == "volume") == volume
        assert all(m.get("Name") != original_volume for m in recovered_pg["Mounts"])
        run([*recovered_compose, "exec", "-T", "postgres", "psql", "-X", "-v", "ON_ERROR_STOP=1",
            "--single-transaction", "-U", config["POSTGRES_USER"], "-d", config["POSTGRES_DB"]], content)
        copy_restored = True
        restored_snapshot = snapshot(recovered_compose)
        save("snapshot-restaurado.json", restored_snapshot)
        assert original_snapshot == restored_snapshot, "No coinciden todas las filas y secuencias."
        for migration in restored_snapshot["tablas"]["esquema_migraciones"]:
            source = root / "infraestructura/local/postgres/migraciones" / migration["archivo"]
            assert hashlib.sha256(source.read_text(encoding="utf-8").encode()).hexdigest() == migration["sha256"].strip()
        print("Restauracion comparada: tablas, secuencias y migraciones coinciden.", flush=True)
        run([*recovered_compose, "up", "-d", "--build", "--wait", "api"])
        evidence["segundos_hasta_api_recuperada"] = round(perf_counter() - start, 3)
        assert http(args.puerto, "/ready")["database"] == "connected"
        assert "Gestión académica" in http(args.puerto, "/")
        assert http(args.puerto, "/api/v1/cursos") == original_snapshot["tablas"]["cursos"]
        evidence["filas_restauradas"] = {name: len(rows) for name, rows in original_snapshot["tablas"].items()}
        evidence["tablas_secuencias_migraciones_iguales"] = True
        student = http(args.puerto, "/api/v1/alumnos", {"nombres": "Sofía", "apellidos": "Quispe Rojas",
            "email": "sofia." + run_id + "@example.com"}, expected=201)
        course = next(row for row in original_snapshot["tablas"]["cursos"] if row["activo"])
        payload = {"alumno_id": student["id"], "curso_id": course["id"]}
        enrollment = http(args.puerto, "/api/v1/matriculas", payload, expected=201)
        http(args.puerto, "/api/v1/matriculas", payload, expected=409)
        http(args.puerto, "/api/v1/alumnos", {key: student[key] for key in ("nombres", "apellidos", "email")}, expected=409)
        save("datos-prueba-copia.json", {"alumno": student, "matricula": enrollment})
        save("snapshot-copia-final.json", snapshot(recovered_compose))
        evidence["alta_y_duplicados_copia"] = True
        evidence["ids_nuevos_copia"] = {"alumno": student["id"], "matricula": enrollment["id"]}
        print("API recuperada verificada: pantallas, lecturas, nuevas altas y duplicados.", flush=True)
    except Exception as caught:
        error = caught
        evidence["error"] = repr(caught)
    finally:
        cleanup_errors = []
        if copy_restored:
            try:
                exported = run([*recovered_compose, "exec", "-T", "postgres", "pg_dump", "-U", config["POSTGRES_USER"],
                    "-d", config["POSTGRES_DB"], "--format=plain", "--clean", "--if-exists", "--no-owner", "--no-privileges"]).stdout
                assert b"PostgreSQL database dump complete" in exported
                (directory / "respaldo-recuperado.sql").write_bytes(exported)
                evidence["respaldo_copia"] = {"archivo": (directory / "respaldo-recuperado.sql").relative_to(root).as_posix(),
                    "sha256": hashlib.sha256(exported).hexdigest(), "bytes": len(exported)}
            except Exception as caught:
                cleanup_errors.append("Exportacion copia: " + repr(caught))
        if copy_started:
            try:
                run([*recovered_compose, "stop"])
            except Exception as caught:
                cleanup_errors.append("Pausa copia: " + repr(caught))
        if paused:
            try:
                run([*origin, "start", "--wait", "postgres"])
                if original_snapshot is not None:
                    assert snapshot(origin) == original_snapshot, "Cambio el contenido principal durante el ensayo."
                assert next(m["Name"] for m in inspect_service(origin, "postgres")["Mounts"] if m["Destination"] == "/var/lib/postgresql/data") == original_volume
                run([*origin, "start", "--wait", "api"])
                assert http(int(config["API_PORT"]), "/ready")["database"] == "connected"
                evidence["principal_reiniciado_sin_cambios"] = True
            except Exception as caught:
                cleanup_errors.append("Reanudacion principal: " + repr(caught))
                # Intentar iniciar la API incluso si la comparacion anterior fallo.
                try:
                    run([*origin, "start", "api"], check=False)
                except Exception as restart_error:
                    cleanup_errors.append("Segundo intento de inicio: " + repr(restart_error))
        evidence["errores_cierre"] = cleanup_errors
        evidence["aprobado"] = error is None and not cleanup_errors
        save("resultado.json", evidence)
        report = json.dumps(evidence, ensure_ascii=False, indent=2) + "\n"
        (evidence_dir / ("etapa-04-recuperacion-" + run_id + ".json")).write_text(report, encoding="utf-8")
        (evidence_dir / "etapa-04-recuperacion.json").write_text(report, encoding="utf-8")
    if not evidence["aprobado"]:
        raise RuntimeError("Ensayo no completado; consultar resultado.json: " + repr(error) + " " + repr(evidence["errores_cierre"]))
    print(json.dumps({"aprobado": True, "segundos_recuperacion": evidence["segundos_hasta_api_recuperada"],
        "filas": evidence["filas_restauradas"], "principal_reiniciado": True, "copia_conservada_detenida": project}, ensure_ascii=False))


if __name__ == "__main__":
    main()

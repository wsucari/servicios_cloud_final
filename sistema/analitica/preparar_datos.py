"""Exporta operaciones registradas y prepara un escenario separado reproducible."""

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import csv
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.dont_write_bytecode = True
import base_datos


def query(sql):
    config = base_datos.settings()
    return json.loads(base_datos.database_command("psql", "-X", "-At", "-U", config["POSTGRES_USER"],
        "-d", config["POSTGRES_DB"], "-c", sql).decode("utf-8"))


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def expected(enrollments, activity):
    counts = Counter(int(row["curso_id"]) for row in enrollments)
    courses = {int(row["curso_id"]): (row["codigo"], row["nombre"]) for row in enrollments}
    hours = defaultdict(lambda: [0, 0])
    errors = Counter()
    for row in activity:
        hour = (datetime.strptime(row["fecha"], "%Y-%m-%d %H:%M:%S") - timedelta(hours=5)).hour
        error = int(row["estado_http"]) >= 400
        hours[hour][0] += 1; hours[hour][1] += int(error)
        if error: errors[int(row["estado_http"])] += 1
    return {"total_matriculas": len(enrollments), "total_solicitudes": len(activity), "total_errores": sum(errors.values()),
        "por_curso": [{"curso_id": key, "codigo": courses[key][0], "nombre": courses[key][1], "matriculas": counts[key]} for key in sorted(counts)],
        "por_hora": [{"hora": key, "solicitudes": values[0], "errores": values[1]} for key, values in sorted(hours.items())],
        "errores": [{"estado_http": key, "cantidad": count} for key, count in sorted(errors.items())]}


def prepare(run_id):
    directory = ROOT / "datos/analitica" / run_id
    directory.mkdir(parents=True)
    cutoff = datetime.now(timezone.utc).isoformat()
    rows = query("SELECT COALESCE(json_agg(t ORDER BY t.id), '[]'::json) FROM (SELECT m.id, m.alumno_id, m.curso_id, c.codigo, c.nombre, m.fecha, m.estado FROM matriculas m JOIN cursos c ON c.id=m.curso_id) t")
    enrollments = [{**row, "fecha": timestamp(row["fecha"])} for row in rows]
    activity = []
    log_files = sorted((ROOT / "datos/logs").rglob("*.jsonl"))
    for path in log_files:
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            record = json.loads(line)
            if not record.get("ruta", "").startswith("/api/v1/") or "estado_http" not in record: continue
            activity.append({"fecha": timestamp(record["timestamp"]), "ruta": record["ruta"], "estado_http": record["estado_http"], "latencia_ms": record["latencia_ms"]})
    rng = random.Random(20261207)
    courses = query("SELECT json_agg(t ORDER BY id) FROM (SELECT id, codigo, nombre FROM cursos) t")
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    load_enrollments = []
    for index in range(100000):
        course = courses[rng.randrange(len(courses))]
        load_enrollments.append({"id": index + 1, "alumno_id": 1 + index % 50000, "curso_id": course["id"],
            "codigo": course["codigo"], "nombre": course["nombre"], "fecha": (start + timedelta(seconds=rng.randrange(31536000))).strftime("%Y-%m-%d %H:%M:%S"), "estado": "ACTIVA"})
    load_activity = [{"fecha": (start + timedelta(seconds=rng.randrange(31536000))).strftime("%Y-%m-%d %H:%M:%S"),
        "ruta": rng.choice(["/api/v1/cursos", "/api/v1/alumnos", "/api/v1/matriculas"]),
        "estado_http": rng.choices([200, 201, 404, 409, 422, 503], weights=[65, 25, 2, 4, 3, 1])[0],
        "latencia_ms": round(rng.uniform(3, 240), 3)} for _ in range(200000)]
    manifest = {"ejecucion": run_id, "fecha_corte": cutoff, "semilla_escenario": 20261207, "fuentes": {},
        "limite": "operacion contiene el corte registrado en este entorno; carga son registros generados y no se publican como operaciones."}
    fields = {"matriculas": ["id", "alumno_id", "curso_id", "codigo", "nombre", "fecha", "estado"], "actividad": ["fecha", "ruta", "estado_http", "latencia_ms"]}
    for name, registrations, requests in [("operacion", enrollments, activity), ("carga", load_enrollments, load_activity)]:
        target = directory / name; target.mkdir()
        checksums = {}
        for stem, values in [("matriculas", registrations), ("actividad", requests)]:
            path = target / (stem + ".csv")
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields[stem], lineterminator="\n")
                writer.writeheader(); writer.writerows(values)
            checksums[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        (target / "esperado.json").write_text(json.dumps(expected(registrations, requests), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        manifest["fuentes"][name] = {"matriculas": len(registrations), "actividad": len(requests), "sha256": checksums}
    (directory / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest

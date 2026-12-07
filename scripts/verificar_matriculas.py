"""Pruebas HTTP/SQL reales: alumnos, matriculas, concurrencia y restauracion."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import subprocess
import sys
from threading import Barrier
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
import base_datos


MAX_ID = (1 << 63) - 1


def main():
    config = base_datos.settings()
    root = base_datos.ROOT
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    base_url = "http://127.0.0.1:" + config["API_PORT"]
    evidence = {"etapa": "02 - Alumnos y matriculas", "ejecucion": run_id, "fecha_utc": datetime.now(timezone.utc).isoformat(), "casos": [], "aprobado": False}
    fixtures = {"ejecucion": run_id, "datos": "Ficticios; dominios example.com; no se envian correos", "alumnos": [], "matriculas": []}

    def http(method, route, payload=None):
        body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(base_url + route, data=body, method=method, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def check(name, method, route, expected, payload=None):
        code, body = http(method, route, payload)
        evidence["casos"].append({"nombre": name, "metodo": method, "ruta": route, "esperado": expected, "obtenido": code, "respuesta": body})
        assert code == expected, (name, code, body)
        return body

    def sql(query, database=None):
        return base_datos.database_command(
            "psql", "-X", "-At", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=sqlstate",
            "-U", config["POSTGRES_USER"], "-d", database or config["POSTGRES_DB"], "-c", query,
        ).decode("utf-8").strip()

    def concurrent_posts(name, route, payload):
        barrier = Barrier(8)

        def send(_):
            barrier.wait(timeout=10)
            return http("POST", route, payload)

        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(send, range(8)))
        codes = [code for code, _ in results]
        evidence["casos"].append({"nombre": name, "solicitudes_simultaneas": 8, "estados": codes, "respuestas": [body for _, body in results]})
        assert codes.count(201) == 1 and codes.count(409) == 7, (name, results)
        return next(body for code, body in results if code == 201)

    def expect_sql_conflict(name, query):
        try:
            sql(query)
        except RuntimeError as error:
            assert "23505" in str(error), (name, str(error))
            evidence["casos"].append({"nombre": name, "sqlstate": "23505", "duplicado_rechazado_por_postgresql": True})
        else:
            raise AssertionError("La base permitio un duplicado: " + name)

    try:
        health = check("Servicio disponible", "GET", "/health", 200)
        assert health["status"] == "ok"
        check("Esquema disponible", "GET", "/ready", 200)
        courses = check("Catalogo conservado", "GET", "/api/v1/cursos", 200)
        previous = json.loads((root / "evidencias/local/etapa-01.json").read_text(encoding="utf-8"))
        assert [row["id"] for row in courses] == [row["id"] for row in previous["cursos"]], "La presentacion conserva los IDs y relaciones."
        assert {row["codigo"] for row in courses} == {"INV-001", "GPR-001", "ADT-001"}
        course_a, course_b = courses[0]["id"], courses[1]["id"]

        email = "ana." + run_id + "@example.com"
        payload = {"nombres": "  Ana   María  ", "apellidos": " Pérez   Torres ", "email": "  " + email.upper() + "  "}
        fixtures["alumnos"].append(payload)
        student = check("Registrar alumno y normalizar", "POST", "/api/v1/alumnos", 201, payload)
        assert student["nombres"] == "Ana María" and student["apellidos"] == "Pérez Torres" and student["email"] == email
        check("Correo duplicado sin distinguir mayusculas", "POST", "/api/v1/alumnos", 409, payload)
        check("Consultar alumno por ID", "GET", "/api/v1/alumnos/" + str(student["id"]), 200)
        found = check("Buscar por correo", "GET", "/api/v1/alumnos?" + urllib.parse.urlencode({"buscar": email, "limite": 1}), 200)
        assert [row["id"] for row in found] == [student["id"]]
        check("Correo invalido", "POST", "/api/v1/alumnos", 422, {**payload, "email": "sin-arroba"})
        check("Nombre vacio", "POST", "/api/v1/alumnos", 422, {**payload, "nombres": "   "})
        check("Campo no permitido", "POST", "/api/v1/alumnos", 422, {**payload, "activo": False})
        check("Alumno inexistente", "GET", "/api/v1/alumnos/" + str(MAX_ID), 404)
        check("ID fuera de bigint", "GET", "/api/v1/alumnos/" + str(MAX_ID + 1), 422)

        race_payload = {"nombres": "Valeria", "apellidos": "Luna Flores", "email": "valeria." + run_id + "@example.com"}
        fixtures["alumnos"].append(race_payload)
        race_student = concurrent_posts("Ocho altas simultaneas del mismo correo", "/api/v1/alumnos", race_payload)

        enrollment_payload = {"alumno_id": student["id"], "curso_id": course_a}
        fixtures["matriculas"].append(enrollment_payload)
        enrollment = check("Registrar matricula", "POST", "/api/v1/matriculas", 201, enrollment_payload)
        assert enrollment["alumno_email"] == email and enrollment["estado"] == "ACTIVA"
        check("Rechazar matricula duplicada", "POST", "/api/v1/matriculas", 409, enrollment_payload)
        check("Consultar matricula por ID", "GET", "/api/v1/matriculas/" + str(enrollment["id"]), 200)
        another_payload = {"alumno_id": student["id"], "curso_id": course_b}
        fixtures["matriculas"].append(another_payload)
        another = check("Mismo alumno en otro curso permitido", "POST", "/api/v1/matriculas", 201, another_payload)
        check("Alumno no existe para matricular", "POST", "/api/v1/matriculas", 404, {"alumno_id": MAX_ID, "curso_id": course_a})
        check("Curso no existe para matricular", "POST", "/api/v1/matriculas", 404, {"alumno_id": student["id"], "curso_id": MAX_ID})
        check("ID negativo", "POST", "/api/v1/matriculas", 422, {"alumno_id": -1, "curso_id": course_a})
        check("ID booleano", "POST", "/api/v1/matriculas", 422, {"alumno_id": True, "curso_id": course_a})
        check("ID string", "POST", "/api/v1/matriculas", 422, {"alumno_id": str(student["id"]), "curso_id": course_a})
        check("ID excesivo", "POST", "/api/v1/matriculas", 422, {"alumno_id": MAX_ID + 1, "curso_id": course_a})
        check("Matricula inexistente", "GET", "/api/v1/matriculas/" + str(MAX_ID), 404)

        race_enrollment_payload = {"alumno_id": race_student["id"], "curso_id": course_a}
        fixtures["matriculas"].append(race_enrollment_payload)
        race_enrollment = concurrent_posts("Ocho matriculas simultaneas del mismo par", "/api/v1/matriculas", race_enrollment_payload)
        assert sql(f"SELECT count(*) FROM matriculas WHERE alumno_id = {race_student['id']} AND curso_id = {course_a}") == "1"
        assert sql("SELECT count(*) FROM alumnos WHERE email = '" + race_payload["email"] + "'") == "1"

        day = enrollment["fecha"][:10]
        filters = {"alumno_id": student["id"], "curso_id": course_a, "estado": "ACTIVA", "desde": day, "hasta": day}
        filtered = check("Filtros alumno curso estado y fecha UTC", "GET", "/api/v1/matriculas?" + urllib.parse.urlencode(filters), 200)
        assert [row["id"] for row in filtered] == [enrollment["id"]]
        one = check("Paginacion limitada", "GET", "/api/v1/matriculas?limite=1", 200)
        assert len(one) == 1
        check("Rango de fechas invertido", "GET", "/api/v1/matriculas?desde=2026-12-05&hasta=2026-12-04", 422)
        check("Fecha maxima sin desbordamiento", "GET", "/api/v1/matriculas?hasta=9999-12-31", 422)
        check("Limite fuera del rango", "GET", "/api/v1/matriculas?limite=0", 422)

        inactive_payload = {"nombres": "Marcos", "apellidos": "Ramos Soto", "email": "marcos." + run_id + "@example.com"}
        fixtures["alumnos"].append(inactive_payload)
        inactive = check("Alumno de prueba inactivo", "POST", "/api/v1/alumnos", 201, inactive_payload)
        sql(f"UPDATE alumnos SET activo = false WHERE id = {inactive['id']}")
        check("Alumno inactivo no se matricula", "POST", "/api/v1/matriculas", 409, {"alumno_id": inactive["id"], "curso_id": course_a})

        expect_sql_conflict("UNIQUE email protege escritura directa", f"INSERT INTO alumnos (nombres, apellidos, email) VALUES ('Prueba', 'SQL', '{email}')")
        expect_sql_conflict("UNIQUE alumno curso protege escritura directa", f"INSERT INTO matriculas (alumno_id, curso_id) VALUES ({student['id']}, {course_a})")
        migration_run = subprocess.run([sys.executable, "-B", str(root / "scripts/migrar_base_datos.py")], capture_output=True, check=True)
        migration_report = json.loads(migration_run.stdout.decode("utf-8"))
        assert migration_report["aplicadas"] == [], migration_report

        backup = base_datos.backup()
        destination = "inudi_verificacion_etapa2_" + run_id
        restored = base_datos.restore(destination)
        tables = ("cursos", "alumnos", "matriculas", "esquema_migraciones", "analisis_ejecuciones")
        counts = {}
        for table in tables:
            order = "archivo" if table == "esquema_migraciones" else "id"
            query = f"SELECT COALESCE(json_agg(t ORDER BY {order}), '[]'::json)::text FROM {table} t"
            original = json.loads(sql(query))
            replica = json.loads(sql(query, destination))
            assert original == replica, "Datos restaurados distintos: " + table
            counts[table] = len(original)
        for sequence in ("alumnos_id_seq", "matriculas_id_seq"):
            query = f"SELECT last_value, is_called FROM {sequence}"
            assert sql(query) == sql(query, destination), "Secuencia restaurada distinta: " + sequence

        evidence.update({
            "aprobado": True,
            "alumnos_creados": [student, race_student, inactive],
            "matriculas_creadas": [enrollment, another, race_enrollment],
            "migracion_idempotente": migration_report,
            "respaldo": backup,
            "restauracion": restored,
            "filas_restauradas_iguales": counts,
            "secuencias_restauradas_iguales": True,
            "limite": "Pruebas en esta unica PC; restauracion en otra base del mismo servidor, sin demostrar continuidad ante fallo fisico del equipo.",
        })
    except Exception as error:
        evidence["error"] = repr(error)
        raise
    finally:
        evidence_dir = root / "evidencias/local"
        data_dir = root / "datos/datasets"
        evidence_dir.mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)
        content = json.dumps(evidence, ensure_ascii=False, indent=2) + "\n"
        (evidence_dir / ("etapa-02-" + run_id + ".json")).write_text(content, encoding="utf-8")
        (evidence_dir / "etapa-02.json").write_text(content, encoding="utf-8")
        (data_dir / ("pruebas-matriculas-" + run_id + ".json")).write_text(json.dumps(fixtures, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Etapa 2 aprobada: {len(evidence['casos'])} casos; concurrencia, SQL y restauracion verificados.")


if __name__ == "__main__":
    main()

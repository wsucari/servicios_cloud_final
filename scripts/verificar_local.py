"""Comprueba la etapa 1 y restaura una copia en otra base, sin modificar la original."""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
import base_datos


def main():
    config = base_datos.settings()
    base_url = "http://127.0.0.1:" + config["API_PORT"]
    responses = {}
    for route in ("/health", "/ready", "/api/v1/cursos", "/api/v1"):
        with urllib.request.urlopen(base_url + route, timeout=10) as response:
            assert response.status == 200, route
            responses[route] = json.load(response)
    assert responses["/ready"]["database"] == "connected"
    courses = responses["/api/v1/cursos"]
    assert len(courses) == 3, "El catalogo inicial debe contener tres cursos ficticios."
    assert {course["codigo"] for course in courses} == {"INV-001", "GPR-001", "ADT-001"}
    assert "Investigación científica" in {course["nombre"] for course in courses}
    for route in ("/docs", "/redoc", "/openapi.json"):
        try:
            urllib.request.urlopen(base_url + route, timeout=10)
        except urllib.error.HTTPError as error:
            assert error.code == 404, route
        else:
            raise AssertionError("Se publican metadatos internos: " + route)

    backup = base_datos.backup()
    destination = "inudi_verificacion_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S%f")
    restored = base_datos.restore(destination)
    query = "SELECT COALESCE(json_agg(c ORDER BY c.id), '[]'::json)::text FROM public.cursos c"
    snapshots = []
    for database in (config["POSTGRES_DB"], destination):
        content = base_datos.database_command(
            "psql", "-X", "-At", "-U", config["POSTGRES_USER"], "-d", database, "-c", query,
        )
        snapshots.append(json.loads(content.decode("utf-8")))
    assert snapshots[0] == snapshots[1], "La restauracion debe conservar los cursos y sus datos."

    evidence = {
        "etapa": "01 - API y catalogo persistente",
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "url_local": base_url,
        "pruebas": {
            "health_http_200": True,
            "ready_con_postgresql": True,
            "catalogo_tres_cursos_ficticios": True,
            "texto_utf8": True,
            "metadatos_publicos_deshabilitados": True,
            "respaldo_sql_sha256": backup["sha256"],
            "restauracion_otra_base": True,
            "datos_originales_y_restaurados_iguales": True,
        },
        "cursos": courses,
        "respaldo": backup,
        "restauracion": restored,
        "limite": "Restauracion verificada en otra base del servidor local de esta PC; no demuestra continuidad ante un fallo fisico del equipo.",
    }
    evidence_path = base_datos.ROOT / "evidencias" / "local" / "etapa-01.json"
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Etapa 1 verificada: API, catalogo, UTF-8, respaldo y restauracion. Evidencia: " + str(evidence_path.relative_to(base_datos.ROOT)))


if __name__ == "__main__":
    main()

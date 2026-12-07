"""Conserva 21 alumnos/matriculas ficticios para probar paginas de 20 en la interfaz."""

from datetime import datetime, timezone
import json
import sys
import urllib.request

sys.dont_write_bytecode = True
import base_datos


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    base_url = "http://127.0.0.1:" + base_datos.settings()["API_PORT"]

    def request(path, payload=None):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(base_url + path, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as response:
            assert response.status == (200 if payload is None else 201)
            return json.load(response)

    active = [course for course in request("/api/v1/cursos") if course["activo"]]
    assert active, "Hace falta un curso activo para preparar las matriculas."
    dataset = {"ejecucion": run_id, "datos": "Ficticios; se conservan sin limpieza", "alumnos": [], "matriculas": []}
    destination = base_datos.ROOT / "datos/datasets" / ("interfaz-paginacion-" + run_id + ".json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        for index in range(1, 22):
            student = request("/api/v1/alumnos", {
                "nombres": ["Camila", "Valeria", "Javier", "Diego", "Sofía"][index % 5], "apellidos": ["Ramos Soto", "Salas Flores", "Ortega Ruiz"][index % 3],
                "email": f"contacto.{run_id}.{index:02d}@example.com",
            })
            dataset["alumnos"].append(student)
            dataset["matriculas"].append(request("/api/v1/matriculas", {
                "alumno_id": student["id"], "curso_id": active[0]["id"],
            }))
    finally:
        destination.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        base_datos.backup()
    print(json.dumps({"dataset": destination.relative_to(base_datos.ROOT).as_posix(), "alumnos": len(dataset["alumnos"]), "matriculas": len(dataset["matriculas"])}))


if __name__ == "__main__":
    main()

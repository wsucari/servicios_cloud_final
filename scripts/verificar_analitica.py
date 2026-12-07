"""Contrasta archivos, ejecucion distribuida y reporte servido, sin crear registros."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def get(path):
    with urllib.request.urlopen("http://127.0.0.1:8010" + path, timeout=15) as response:
        return response.read().decode("utf-8")


def main():
    run = load(ROOT / "evidencias/analitica/ejecucion-actual.json")
    assert run["aprobado"] and run["tablas_secuencias_restauradas_iguales"]
    directory = ROOT / run["ruta"]
    manifest = load(directory / "manifest.json")
    for source in ("carga", "operacion"):
        assert load(directory / source / "esperado.json") == load(directory / "salidas" / source / "resumen.json")
        for name, checksum in manifest["fuentes"][source]["sha256"].items():
            assert hashlib.sha256((directory / source / name).read_bytes()).hexdigest() == checksum
    execution = load(directory / "salidas/ejecucion.json")
    executors = [item for item in execution["ejecutores"] if item["id"] != "driver"]
    assert len(executors) == 2 and all(item["completedTasks"] > 0 and item["failedTasks"] == 0 for item in executors)
    assert len({item["hostPort"].rsplit(":", 1)[0] for item in executors}) == 2
    assert len(execution["cache"]) == 4
    assert all(item["numCachedPartitions"] == 8 and item["memoryUsed"] > 0 and item["diskUsed"] == 0 for item in execution["cache"])
    assert load(directory / "dag.json")
    report = json.loads(get("/api/v1/reportes"))
    cutoff = report.pop("fecha_corte")
    assert report == load(directory / "salidas/operacion/resumen.json")
    assert json.loads(get("/health")) == {"status": "ok"}
    assert json.loads(get("/ready"))["status"] == "ready"
    page = get("/").lower()
    forbidden = ["laboratorio local", "prototipo académico", "servicios cloud", "textos ia", "0.5.0", "?v="]
    assert not [term for term in forbidden if term in page]
    assert "inudi" in page and 'id="view-reportes"' in page
    for path in ("/docs", "/redoc", "/openapi.json"):
        try:
            get(path)
        except urllib.error.HTTPError as error:
            assert error.code == 404
        else:
            raise AssertionError(path + " no debe publicar metadatos")
    evidence = {"aprobado": True, "fecha_utc": datetime.now(timezone.utc).isoformat(), "corte": cutoff,
        "ejecucion": run["ejecucion"], "sha256_entradas_iguales": True, "dos_referencias_iguales": True,
        "reporte_http_igual": True, "presentacion_http_sin_notas": True, "metadatos_no_publicados": True,
        "tareas_por_ejecutor": {item["hostPort"]: item["completedTasks"] for item in executors},
        "particiones_en_cache": sum(item["numCachedPartitions"] for item in execution["cache"]),
        "bytes_en_cache": sum(item["memoryUsed"] for item in execution["cache"]),
        "matriculas_publicadas": report["total_matriculas"], "solicitudes_publicadas": report["total_solicitudes"]}
    target = ROOT / "evidencias/analitica/verificacion-http.json"
    target.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    main()

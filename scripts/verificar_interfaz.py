"""Verifica recursos HTTP de la interfaz y restaura datos en otra base de esta PC.

La prueba visual y las interacciones del navegador se registran por separado.
"""

from datetime import datetime, timezone
import json
import sys
import urllib.request

sys.dont_write_bytecode = True
import base_datos


def main():
    config = base_datos.settings()
    base_url = "http://127.0.0.1:" + config["API_PORT"]
    evidence = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "http": [], "aprobado": False}
    for path, content_type in (("/", "text/html"), ("/assets/app.js", "javascript"),
                               ("/assets/styles.css", "text/css"), ("/assets/favicon.svg", "image/svg+xml"),
                               ("/api/v1", "application/json"), ("/ready", "application/json")):
        with urllib.request.urlopen(base_url + path, timeout=15) as response:
            assert response.status == 200
            assert content_type in response.headers["Content-Type"], path
            assert response.read(), path
            evidence["http"].append({"ruta": path, "estado": response.status, "tipo": response.headers["Content-Type"]})

    backup = base_datos.backup()
    destination = "inudi_interfaz_" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    restored = base_datos.restore(destination)

    def sql(query, database):
        return base_datos.database_command("psql", "-X", "-At", "-v", "ON_ERROR_STOP=1",
            "-U", config["POSTGRES_USER"], "-d", database, "-c", query).decode("utf-8").strip()

    counts = {}
    for table in ("cursos", "alumnos", "matriculas", "esquema_migraciones", "analisis_ejecuciones"):
        order = "archivo" if table == "esquema_migraciones" else "id"
        query = f"SELECT COALESCE(json_agg(t ORDER BY {order}), '[]'::json)::text FROM {table} t"
        original = json.loads(sql(query, config["POSTGRES_DB"]))
        assert original == json.loads(sql(query, destination)), table
        counts[table] = len(original)
    for sequence in ("cursos_id_seq", "alumnos_id_seq", "matriculas_id_seq", "analisis_ejecuciones_id_seq"):
        query = f"SELECT last_value, is_called FROM {sequence}"
        assert sql(query, config["POSTGRES_DB"]) == sql(query, destination), sequence
    evidence.update(aprobado=True, respaldo=backup, restauracion=restored,
        filas_iguales=counts, secuencias_iguales=True,
        limite="Restauracion en otra base del mismo PostgreSQL en esta PC; no prueba fallo fisico ni recreacion completa del entorno.")
    output = base_datos.ROOT / "evidencias/local/etapa-03-http-restauracion.json"
    output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    main()

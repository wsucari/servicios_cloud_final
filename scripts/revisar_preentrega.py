"""Auditoría previa: lecturas y entradas inválidas, sin altas ni ensayos destructivos."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep, time
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
import kubernetes_local as k
import monitoreo_local as m

ROOT = k.ROOT
OUT = ROOT / "evidencias/cuotas/revision-sistema"
OUT.mkdir(parents=True, exist_ok=True)


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class HTMLIds(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids = []; self.tags = {}; self.references = []

    def handle_starttag(self, tag, attrs):
        self.ids.extend(value for name, value in attrs if name == "id")
        self.tags.update({value: tag for name, value in attrs if name == "id"})
        if tag == "use":
            self.references.extend(value[1:] for name, value in attrs if name == "href" and value.startswith("#"))


def main():
    report = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "comprobaciones_ok": False,
              "tipo": "Lecturas, validación y auditoría de evidencias; no repite carga/fallo/Spark"}
    results = []

    def request(route, expected=200, payload=None):
        req = urllib.request.Request("http://127.0.0.1:8010" + route,
            data=None if payload is None else json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "Connection": "close"})
        try:
            response = urllib.request.urlopen(req, timeout=15)
        except urllib.error.HTTPError as caught:
            response = caught
        with response:
            body = response.read()
            row = {"metodo": req.get_method(), "ruta": route, "estado": response.code,
                   "instancia": response.headers.get("X-INUDI-Instancia")}
        results.append(row)
        assert row["estado"] == expected, row
        return body

    try:
        original = k.snapshot()
        assert original == read("evidencias/diseno/snapshot-datos.json")
        report["datos_y_secuencias_iguales_al_cierre_anterior"] = True
        report["conteos"] = {name: len(rows) for name, rows in original["tablas"].items()}
        migrations = original["tablas"]["esquema_migraciones"]
        for row in migrations:
            path = ROOT / "infraestructura/local/postgres/migraciones" / row["archivo"]
            key = next(key for key in row if "sha" in key)
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row[key], path
        report["migraciones_aplicadas_sin_editar"] = len(migrations)
        query = "SELECT json_agg(t) FROM (SELECT conname, pg_get_constraintdef(oid) AS definicion FROM pg_constraint WHERE conrelid IN ('alumnos'::regclass,'matriculas'::regclass) ORDER BY conname) t"
        constraints = json.loads(k.sql(query))
        assert {"alumnos_email_unico", "alumnos_email_normalizado", "matriculas_alumno_curso_unico"} <= {r["conname"] for r in constraints}
        assert k.sql("SELECT count(*) FROM alumnos WHERE email <> lower(btrim(email))") == "0"
        assert k.sql("SELECT count(*) FROM (SELECT email FROM alumnos GROUP BY email HAVING count(*)>1) t") == "0"
        assert k.sql("SELECT count(*) FROM (SELECT alumno_id,curso_id FROM matriculas GROUP BY alumno_id,curso_id HAVING count(*)>1) t") == "0"
        k.write_json(OUT / "restricciones-postgresql.json", constraints)
        report["restricciones_y_datos_sin_duplicados"] = True

        assert json.loads(request("/health"))["status"] == "ok"
        assert json.loads(request("/ready"))["database"] == "connected"
        resources = {"/": "index.html", "/assets/app.js": "app.js", "/assets/styles.css": "styles.css", "/assets/favicon.svg": "favicon.svg"}
        for route, name in resources.items():
            served = request(route).decode("utf-8").replace("\r\n", "\n")
            assert served == (ROOT / "sistema/api/app/static" / name).read_text(encoding="utf-8")
        html = request("/").decode("utf-8")
        for term in ("laboratorio local", "prototipo académico", "servicios cloud", "textos ia", "?v=", "0.6.0", "0.6.1"):
            assert term not in html.lower(), term
        ids = HTMLIds(); ids.feed(html)
        assert len(ids.ids) == len(set(ids.ids))
        assert ids.tags["refresh"] == "button" and ids.tags["icon-refresh"] == "symbol"
        assert all(ids.tags[ref] == "symbol" for ref in ids.references)
        assert {"view-cursos", "view-alumnos", "view-matriculas", "view-reportes", "student-dialog", "enrollment-dialog"} <= set(ids.ids)
        subprocess.run(["node", "--check", "sistema/api/app/static/app.js"], cwd=ROOT, check=True)
        report["recursos_publicados_iguales_al_codigo_y_js_valido"] = True
        report["presentacion_html_sin_notas_internas"] = True
        for route in ("/docs", "/redoc", "/openapi.json", "/metrics", "/api/v1/alumnos/9223372036854775807"):
            request(route, 404)
        for route in ("/api/v1/alumnos?limite=0", "/api/v1/matriculas?desde=2026-12-08&hasta=2026-12-07", "/api/v1/alumnos/9223372036854775808"):
            request(route, 422)
        # Estas entradas se rechazan antes de ejecutar SQL: no consumen secuencias del principal.
        request("/api/v1/alumnos", 422, {"nombres": "", "apellidos": "", "email": "incorrecto"})
        request("/api/v1/matriculas", 422, {"alumno_id": -1, "curso_id": 0})
        for _ in range(6):
            for route in ("/api/v1/cursos", "/api/v1/alumnos?limite=5", "/api/v1/matriculas?limite=5", "/api/v1/reportes"):
                request(route)
        balances = Counter(r["instancia"] for r in results if r["instancia"])
        assert len(balances) == 2
        report["balanceo_observado"] = dict(balances)
        report["http"] = results

        analysis = read("evidencias/analitica/ejecucion-actual.json")
        assert analysis["aprobado"] and not analysis["errores_cierre"]
        directory = ROOT / analysis["ruta"]
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        for category in ("carga", "operacion"):
            for name, digest in manifest["fuentes"][category]["sha256"].items():
                assert hashlib.sha256((directory/category/name).read_bytes()).hexdigest() == digest
            assert json.loads((directory/category/"esperado.json").read_text(encoding="utf-8")) == json.loads((directory/"salidas"/category/"resumen.json").read_text(encoding="utf-8"))
        execution = json.loads((directory/"salidas/ejecucion.json").read_text(encoding="utf-8"))
        executors = [e for e in execution["ejecutores"] if e["id"] != "driver"]
        assert len(executors) == 2 and all(e["completedTasks"] > 0 and e["failedTasks"] == 0 for e in executors)
        assert all(e["numCachedPartitions"] == 8 and e["memoryUsed"] > 0 and e["diskUsed"] == 0 for e in execution["cache"])
        published = json.loads(request("/api/v1/reportes")); cutoff = published.pop("fecha_corte")
        assert published == json.loads((directory/"salidas/operacion/resumen.json").read_text(encoding="utf-8"))
        assert json.loads((directory/"dag.json").read_text(encoding="utf-8")) and (directory/"dag.mmd").exists()
        report["spark_archivos_referencias_cache_dag_y_reporte_coherentes"] = True
        report["reporte"] = {"corte": cutoff, "matriculas_del_corte": published["total_matriculas"], "matriculas_actuales": len(original["tablas"]["matriculas"]),
            "nota": "El reporte publicado conserva su corte previo; la prueba de cuotas reprocesó fuentes conservadas sin publicar otro reporte."}

        load = read("evidencias/carga/resultado-actual.json")
        assert load["aprobado"] and not load["errores_cierre"]
        history = ROOT / load["directorio"]
        assert hashlib.sha256((history/"protocolo.md").read_bytes()).hexdigest() == load["protocolo_sha256"]
        samples = [json.loads(line) for line in (history/"http.jsonl").read_text(encoding="utf-8").splitlines()]
        assert len(samples) == 2700 and all(r["estado"] == 200 for r in samples)
        assert [d["destino"] for d in load["escalado"]] == [3, 2]
        report["prueba_historica_carga_fallo_integridad_verificada"] = {"lecturas_http200": len(samples), "recuperacion_segundos": load["fallo"]["segundos"]}

        deploy = k.get("deployment/matriculas")
        assert deploy["spec"]["replicas"] == deploy["status"]["readyReplicas"] == 2
        deadline = monotonic() + 60
        while True:
            targets = m.request("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
            if len(targets) == 6 and all(t["health"] == "up" for t in targets): break
            if monotonic() >= deadline: raise AssertionError("Descubrimiento de métricas sin seis objetivos saludables")
            sleep(3)
        report["seis_objetivos_saludables"] = [{"job": t["labels"]["job"], "salud": t["health"]} for t in targets]
        wanted = read("config/monitoreo/grafana/panel.json")
        # Espera la actualización del proveedor de archivos, no un cambio de servicios.
        deadline = monotonic() + 45
        while True:
            actual = m.request("http://127.0.0.1:3010/api/dashboards/uid/inudi-servicios")["dashboard"]
            if actual["panels"] == wanted["panels"]: break
            if monotonic() >= deadline: raise AssertionError("Grafana no aprovisionó el panel actualizado")
            sleep(3)
        k.write_json(OUT/"dashboard-servido.json", actual)
        assert len(actual["panels"]) == 10
        queries = [{"refId": f"P{p['id']}", "datasource": {"type": "prometheus", "uid": "inudi-prometheus"},
                    "expr": p["targets"][0]["expr"], "range": True, "intervalMs": 15000, "maxDataPoints": 100} for p in actual["panels"]]
        payload = {"from": str(int((time()-900)*1000)), "to": str(int(time()*1000)), "queries": queries}
        req = urllib.request.Request("http://127.0.0.1:3010/api/ds/query", json.dumps(payload).encode(),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=25) as backend:
            response = json.load(backend)
        assert len(response["results"]) == 10
        for key, value in response["results"].items():
            assert not value.get("error") and value.get("status", 200) == 200, (key, value)
            assert value.get("frames"), key
        k.write_json(OUT/"consultas-diez-paneles.json", response)
        report["diez_consultas_grafana_sin_error_y_configuracion_aplicada"] = True
        report["paneles_sin_superposicion"] = all(not (a["gridPos"]["x"] < b["gridPos"]["x"]+b["gridPos"]["w"] and b["gridPos"]["x"] < a["gridPos"]["x"]+a["gridPos"]["w"] and a["gridPos"]["y"] < b["gridPos"]["y"]+b["gridPos"]["h"] and b["gridPos"]["y"] < a["gridPos"]["y"]+a["gridPos"]["h"]) for i,a in enumerate(actual["panels"]) for b in actual["panels"][i+1:])
        assert report["paneles_sin_superposicion"]
        assert original == k.snapshot(), "La revisión modificó datos o secuencias."
        quotas = read("evidencias/cuotas/verificacion.json")
        spark_quota = read("evidencias/cuotas/spark-con-cuotas.json")
        visual = read("evidencias/capturas/revision-visual.json")
        assert quotas["aprobado"] and spark_quota["aprobado"] and visual["aprobado"]
        for filename, expected in visual["sha256"].items():
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest() == expected
        report.update(comprobaciones_ok=True, datos_principales_sin_cambios=True, listo_para_redactar_con_salvedades=True,
            cuotas_disco_red_verificadas=True, capturas_revisadas=True,
            listo_para_entregar=False, pendientes=["Aceptación académica de la adaptación exclusivamente local sin confirmar",
              "Informe técnico y diapositivas"])
    except BaseException as error:
        report["error"] = repr(error)
        raise
    finally:
        k.write_json(OUT/"revision.json", report)
        print(json.dumps({key: value for key, value in report.items() if key not in ("http", "seis_objetivos_saludables")}, ensure_ascii=False))


if __name__ == "__main__":
    main()

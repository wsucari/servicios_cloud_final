"""Ensayo acotado: carga, escalado por metricas, pod eliminado y restauracion SQL."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import threading
from time import monotonic, sleep, time
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
import base_datos
import kubernetes_local as k
import escalado_local as scaling

ROOT = k.ROOT
BASE = "http://127.0.0.1:8010"
QUERIES = {
    "replicas": 'sum(up{job="api"})',
    "trafico": 'sum(rate(inudi_http_solicitudes_total{metodo="GET",ruta=~"/api/v1/.*"}[1m]))',
    "cpu": '100*rate(inudi_contenedor_cpu_segundos_total{job="api"}[1m])',
    "ram": 'inudi_contenedor_memoria_bytes{job="api"}',
    "p95": 'histogram_quantile(0.95,sum by(le)(rate(inudi_http_duracion_segundos_bucket[1m])))',
    "sonda": 'probe_success{job="disponibilidad"}',
}


def stamp(): return datetime.now(timezone.utc).isoformat()


def ready(pod):
    return not pod["metadata"].get("deletionTimestamp") and any(row["type"] == "Ready" and row["status"] == "True" for row in pod.get("status", {}).get("conditions", []))


def pods():
    return [pod for pod in k.get("pods")["items"] if pod["metadata"].get("labels", {}).get("app") == "matriculas"]


def mib(value):
    match = re.fullmatch(r"([\d.]+)([KMGT]?i?B)", value.strip())
    return float(match[1]) * {"B": 1/1024**2, "kB": 1/1024, "KB": 1/1024, "KiB": 1/1024, "MB": 1, "MiB": 1, "GB": 1024, "GiB": 1024}[match[2]]


def sample(phase, directory):
    deployment = k.get("deployment/matriculas")
    running_pods = pods()
    stats = [json.loads(line) for line in k.run(["docker", "stats", "--no-stream", "--format", "{{json .}}"], timeout=25).stdout.splitlines() if line]
    node = next(item for item in stats if item["Name"] == k.NODE)
    row = {"fecha_utc": stamp(), "epoch": time(), "fase": phase, "windows_libre_mib": scaling.windows_memory(),
        "nodo_mib": mib(node["MemUsage"].split("/")[0]), "deseadas": deployment["spec"]["replicas"],
        "listas": sum(ready(pod) for pod in running_pods), "docker": stats,
        "pods": [{"nombre": pod["metadata"]["name"], "uid": pod["metadata"]["uid"], "listo": ready(pod),
            "contenedores": pod.get("status", {}).get("containerStatuses", [])} for pod in running_pods]}
    row["prometheus"] = {}
    for name, expression in QUERIES.items():
        try: row["prometheus"][name] = scaling.query(expression)
        except Exception as error: row["prometheus"][name] = {"error": repr(error)}
    with (directory / "muestras.jsonl").open("a", encoding="utf-8") as stream: stream.write(json.dumps(row) + "\n")
    k.write_json(ROOT / "evidencias/carga/estado-ensayo.json", {key: row[key] for key in ("fecha_utc", "fase", "deseadas", "listas", "windows_libre_mib", "nodo_mib")})
    return row


def http(path, payload=None, timeout=3):
    started = time(); clock = monotonic(); status = 0; content = b""; instance = None; error = None
    request = urllib.request.Request(BASE + path, data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Connection": "close"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status; content = response.read(); instance = response.headers.get("X-INUDI-Instancia")
    except urllib.error.HTTPError as caught:
        status = caught.code; content = caught.read(); instance = caught.headers.get("X-INUDI-Instancia")
    except Exception as caught: error = repr(caught)
    row = {"epoch": started, "fecha_utc": datetime.fromtimestamp(started, timezone.utc).isoformat(), "ruta": path,
        "metodo": "GET" if payload is None else "POST", "estado": status, "ms": (monotonic()-clock)*1000,
        "instancia": instance, "error": error, "bytes": len(content)}
    return row, json.loads(content) if content.startswith((b"{", b"[")) else None


class Load:
    def __init__(self, phase, rps, routes, config, directory, duration):
        self.phase = phase; self.rps = rps; self.routes = routes; self.config = config; self.directory = directory
        self.rows = []; self.lock = threading.Lock(); self.stop_event = threading.Event()
        self.capacity = threading.BoundedSemaphore(config["concurrencia_maxima"])
        self.pool = ThreadPoolExecutor(max_workers=config["concurrencia_maxima"])
        self.thread = threading.Thread(target=self.produce, daemon=True)
        self.started = time()
        self.deadline = monotonic() + duration
        self.thread.start()

    def save(self, row):
        row["fase"] = self.phase
        with self.lock:
            self.rows.append(row)
            with (self.directory / "http.jsonl").open("a", encoding="utf-8") as stream: stream.write(json.dumps(row) + "\n")

    def work(self, path):
        try:
            row, _ = http(path, timeout=self.config["timeout_http_segundos"]); self.save(row)
        finally: self.capacity.release()

    def produce(self):
        if not self.rps: return
        begin = monotonic(); number = 0
        while not self.stop_event.is_set() and monotonic() < self.deadline:
            wait = begin + number/self.rps-monotonic()
            if wait > 0 and self.stop_event.wait(wait): break
            if monotonic() >= self.deadline: break
            route = self.routes[number % len(self.routes)]; number += 1
            if self.capacity.acquire(blocking=False): self.pool.submit(self.work, route)
            else: self.save({"epoch": time(), "fecha_utc": stamp(), "ruta": route, "metodo": "GET", "estado": 0, "ms": 0,
                "instancia": None, "error": "concurrencia_agotada", "bytes": 0})

    def finish(self):
        self.stop_event.set(); self.thread.join(); self.pool.shutdown(wait=True)
        return self.rows


def percentile(values, fraction):
    return sorted(values)[max(0, math.ceil(len(values)*fraction)-1)] if values else None


def main():
    identifier = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = ROOT / "evidencias/carga" / identifier; directory.mkdir(parents=True)
    config = json.loads(scaling.CONFIG_PATH.read_text(encoding="utf-8"))
    k.write_json(directory / "parametros.json", config)
    protocol = ROOT / "docs/PROTOCOLO_CARGA_Y_FALLO.md"
    (directory / "protocolo.md").write_bytes(protocol.read_bytes())
    evidence = {"ejecucion": identifier, "fecha_utc": stamp(), "aprobado": False, "directorio": directory.relative_to(ROOT).as_posix(),
        "protocolo_sha256": hashlib.sha256(protocol.read_bytes()).hexdigest(), "fases": [], "eventos": []}
    controller = scaling.Controller(config, directory); samples = []; enrollment = None; pending_error = None
    phases = [("reposo", config["reposo_segundos"], 0, False), ("dos_replicas", config["carga_fija_segundos"], config["solicitudes_por_segundo"], False),
        ("escalado", config["escalado_segundos"], config["solicitudes_por_segundo"], True),
        ("fallo", config["fallo_segundos"], config["solicitudes_por_segundo"], True), ("descenso", config["descenso_segundos"], 0, True)]
    try:
        assert k.node_running()
        if config.get("pausar_grafana_durante_carga"):
            import monitoreo_local
            k.run([*monitoreo_local.COMPOSE, "stop", "grafana"])
        assert k.get("deployment/matriculas")["spec"]["replicas"] == 2 and len([pod for pod in pods() if ready(pod)]) == 2
        for name in ("inudi-analitica-driver-1", "inudi-analitica-worker-1-1", "inudi-analitica-worker-2-1"):
            state = json.loads(k.run(["docker", "inspect", name]).stdout)[0]["State"]
            assert not state["Running"], "Spark debe estar detenido."
        backup_before = base_datos.backup(); original = k.snapshot(); k.write_json(directory / "datos-originales.json", original)
        assert scaling.windows_memory() >= config["memoria_libre_para_escalar_mib"], "Sin margen inicial para tres replicas."
        row, student = http("/api/v1/alumnos", {"nombres": "Elena", "apellidos": "Rojas Salazar", "email": "elena." + identifier.lower() + "@example.com"})
        assert row["estado"] == 201, row
        row, courses = http("/api/v1/cursos"); assert row["estado"] == 200
        payload = {"alumno_id": student["id"], "curso_id": next(course["id"] for course in courses if course["activo"])}
        with ThreadPoolExecutor(max_workers=8) as pool:
            registration = list(pool.map(lambda _: http("/api/v1/matriculas", payload), range(8)))
        assert Counter(row[0]["estado"] for row in registration) == {201: 1, 409: 7}, registration
        enrollment = next(row[1] for row in registration if row[0]["estado"] == 201)
        fixture = {"alumno": student, "matricula": enrollment, "registro_concurrente": registration}
        k.write_json(ROOT / "datos/datasets" / ("prueba-carga-" + identifier + ".json"), fixture)
        evidence.update(respaldo_previo=backup_before, matricula=enrollment, duplicados_iniciales={"creada": 1, "rechazadas": 7})
        routes = ["/api/v1/cursos", "/api/v1/alumnos?limite=20", "/api/v1/matriculas?limite=20", "/api/v1/reportes", "/api/v1/matriculas/" + str(enrollment["id"])]
        failure = None; fault_snapshot = None
        for name, duration, rps, automatic in phases:
            if name == "fallo": assert any(row["listas"] == 3 for row in samples), "No se observaron tres replicas antes del fallo."
            start = monotonic(); start_epoch = time(); next_sample = start; load = Load(name, rps, routes, config, directory, duration)
            evidence["eventos"].append({"fase": name, "inicio": start_epoch})
            print("FASE " + name + ": " + str(duration) + " s, " + str(rps) + " solicitudes/s.", flush=True)
            try:
                while monotonic()-start < duration:
                    if name == "fallo" and failure is None and monotonic()-start >= config["instante_fallo_segundos"]:
                        candidates = [pod for pod in pods() if ready(pod)]; assert len(candidates) == 3
                        selected = candidates[0]["metadata"]
                        (directory / ("log-pod-interrumpido-" + selected["name"] + ".txt")).write_bytes(k.kubectl("logs", selected["name"], "-n", "inudi").stdout)
                        fault_snapshot = k.snapshot(); k.write_json(directory / "datos-antes-fallo.json", fault_snapshot)
                        failure = {"pod": selected["name"], "uid": selected["uid"], "inicio": time(), "tipo": "eliminacion_forzada_pod_sin_estado"}
                        k.kubectl("delete", "pod", selected["name"], "-n", "inudi", "--grace-period=0", "--force", "--wait=false")
                        print("FALLO INYECTADO: " + selected["name"], flush=True)
                    if monotonic() >= next_sample:
                        state = sample(name, directory); samples.append(state)
                        assert state["windows_libre_mib"] >= config["memoria_libre_minima_mib"], "Abortado: memoria libre de Windows bajo el margen."
                        assert state["nodo_mib"] <= config["memoria_nodo_maxima_mib"], "Abortado: memoria del nodo supera el margen."
                        if automatic: controller.step(state["deseadas"], state["windows_libre_mib"], state["nodo_mib"])
                        if failure and "fin" not in failure:
                            if state["listas"] == 3 and all(pod["uid"] != failure["uid"] for pod in state["pods"]):
                                failure.update(fin=time(), segundos=time()-failure["inicio"], pods_finales=state["pods"])
                                assert k.snapshot() == fault_snapshot, "El fallo altero filas/secuencias."
                                failure["datos_secuencias_iguales"] = True
                                print("RECUPERACION: " + str(round(failure["segundos"], 3)) + " s.", flush=True)
                            elif time()-failure["inicio"] > config["recuperacion_maxima_segundos"]:
                                raise AssertionError("No se recuperaron tres pods en el plazo previsto.")
                        next_sample = max(next_sample + config["intervalo_muestreo_segundos"], monotonic())
                    sleep(.2)
            finally:
                rows = load.finish()
                bad = [row for row in rows if row["estado"] != 200 or not row["instancia"]]
                phase = {"nombre": name, "inicio": start_epoch, "fin": time(), "duracion_programada": duration, "rps_objetivo": rps,
                    "solicitudes": len(rows), "errores": len(bad), "errores_porcentaje": 100*len(bad)/len(rows) if rows else 0,
                    "p50_ms": percentile([row["ms"] for row in rows], .5), "p95_ms": percentile([row["ms"] for row in rows], .95),
                    "p99_ms": percentile([row["ms"] for row in rows], .99), "instancias": dict(Counter(row["instancia"] for row in rows if row["instancia"]))}
                evidence["fases"].append(phase); k.write_json(directory / ("resumen-" + name + ".json"), phase)
            if rps:
                assert phase["errores_porcentaje"] <= config["error_maximo_porcentaje"], phase
                assert phase["p95_ms"] <= config["p95_maximo_ms"], phase
                assert phase["solicitudes"] >= rps*duration*config["porcentaje_minimo_envios"]/100, phase
        assert failure and failure.get("segundos", math.inf) <= config["recuperacion_maxima_segundos"]
        assert [row["destino"] for row in controller.decisions] == [3, 2], controller.decisions
        assert any(row["listas"] == 2 for row in samples if row["fase"] == "descenso")
        assert k.get("deployment/matriculas")["spec"]["replicas"] == 2
        row, checked_enrollment = http("/api/v1/matriculas/" + str(enrollment["id"])); assert checked_enrollment == enrollment
        with ThreadPoolExecutor(max_workers=8) as pool: duplicates = list(pool.map(lambda _: http("/api/v1/matriculas", payload), range(8)))
        assert all(row[0]["estado"] == 409 for row in duplicates)
        final = k.snapshot(); k.write_json(directory / "datos-finales.json", final)
        for table, old_rows in original["tablas"].items():
            assert all(row in final["tablas"][table] for row in old_rows), table
        assert len(final["tablas"]["alumnos"]) == len(original["tablas"]["alumnos"]) + 1
        assert len(final["tablas"]["matriculas"]) == len(original["tablas"]["matriculas"]) + 1
        backup = base_datos.backup(); restored = base_datos.restore("inudi_carga_" + identifier.lower())
        assert k.snapshot(restored["destino"]) == final
        end_epoch = time()
        for name, expression in QUERIES.items():
            params = urllib.parse.urlencode({"query": expression, "start": evidence["eventos"][0]["inicio"], "end": end_epoch, "step": "5s"})
            history = m_request("http://127.0.0.1:9090/api/v1/query_range?" + params)
            k.write_json(directory / ("prometheus-" + name + ".json"), history)
        evidence.update(aprobado=True, fallo=failure, escalado=controller.decisions, respaldo=backup, restauracion=restored,
            cinco_tablas_cuatro_secuencias_restauradas=True, duplicados_finales=8,
            filas_finales={name: len(rows) for name, rows in final["tablas"].items()},
            windows_libre_minima_mib=min(row["windows_libre_mib"] for row in samples), nodo_maximo_mib=max(row["nodo_mib"] for row in samples))
    except BaseException as error:
        pending_error = error; evidence["error"] = repr(error)
    finally:
        close_errors = []
        try:
            if k.get("deployment/matriculas")["spec"]["replicas"] != 2:
                k.kubectl("scale", "deployment/matriculas", "-n", "inudi", "--replicas=2")
            k.kubectl("rollout", "status", "deployment/matriculas", "-n", "inudi", "--timeout=90s")
            k.export_state()
            base_datos.backup()
            if config.get("pausar_grafana_durante_carga"):
                import monitoreo_local
                monitoreo_local.start()
        except Exception as error: close_errors.append(repr(error))
        evidence["errores_cierre"] = close_errors
        evidence["aprobado"] = evidence["aprobado"] and pending_error is None and not close_errors
        k.write_json(directory / "resultado.json", evidence)
        k.write_json(ROOT / "evidencias/carga/resultado-actual.json", evidence)
    print(json.dumps({"aprobado": evidence["aprobado"], "ejecucion": identifier, "fases": evidence["fases"], "error": evidence.get("error")}), flush=True)
    if not evidence["aprobado"]: raise RuntimeError("Ensayo no aprobado; revisar archivos conservados: " + repr(pending_error))


def m_request(url):
    from monitoreo_local import request
    return request(url)


if __name__ == "__main__": main()

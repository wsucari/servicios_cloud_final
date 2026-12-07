"""Verifica replicas, balanceo, aislamiento, reemplazo de pod y respaldo/restauracion.

Conserva un alumno/matricula ficticios nuevos en la base principal por ejecucion.
El pod eliminado es sin estado; sus logs se guardan antes y permanecen en el repo.
"""

from datetime import datetime, timezone
import json
import sys
from time import perf_counter, sleep
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
import base_datos
import kubernetes_local as k


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    evidence = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "aprobado": False, "casos": []}
    base = "http://127.0.0.1:" + base_datos.settings()["API_PORT"]

    def http(path, payload=None, expected=200):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(base + path, data=body, headers={"Content-Type": "application/json", "Connection": "close"})
        start = perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                status, content, instance = response.status, response.read(), response.headers.get("X-INUDI-Instancia")
        except urllib.error.HTTPError as error:
            status, content, instance = error.code, error.read(), error.headers.get("X-INUDI-Instancia")
        result = {"ruta": path, "estado": status, "instancia": instance, "ms": round((perf_counter() - start) * 1000, 3)}
        evidence["casos"].append(result)
        assert status == expected and instance, result
        return json.loads(content) if content.startswith((b"[", b"{")) else content.decode("utf-8"), instance

    def pods():
        return [p for p in k.get("pods")["items"] if p["metadata"].get("labels", {}).get("app") == "matriculas"]

    def ready(pod):
        return any(c["type"] == "Ready" and c["status"] == "True" for c in pod.get("status", {}).get("conditions", []))

    try:
        k.kubectl("rollout", "status", "deployment/matriculas", "-n", "inudi", "--timeout=90s")
        before_pods = pods()
        assert len(before_pods) == 2 and all(ready(p) for p in before_pods)
        k.write_json(k.EVIDENCE / ("pods-antes-" + run_id + ".json"), before_pods)
        observations = [http("/api/v1/cursos")[1] for _ in range(30)]
        assert len(set(observations)) == 2, observations
        evidence["balanceo"] = {name: observations.count(name) for name in set(observations)}
        for path in ("/", "/assets/styles.css", "/assets/app.js", "/assets/favicon.svg", "/ready", "/health"):
            http(path)
        print("Dos replicas saludables; 30 solicitudes distribuidas entre ambas.", flush=True)

        connection = json.loads((k.ROOT / "config/kubernetes/conexion-generada.json").read_text(encoding="utf-8"))
        ip = next(item for item in connection["items"] if item["kind"] == "EndpointSlice")["endpoints"][0]["addresses"][0]
        probe_name = "aislamiento-" + run_id[-10:]
        code = "import socket,sys\ntry:\n s=socket.create_connection((" + repr(ip) + ",5432),2);s.close();print('ACCESO_INDEBIDO');sys.exit(1)\nexcept OSError:\n print('TCP_POSTGRES_BLOQUEADO')"
        probe = {"apiVersion": "v1", "kind": "Pod", "metadata": {"name": probe_name, "namespace": "inudi", "labels": {"app": "sonda-aislada"}},
            "spec": {"restartPolicy": "Never", "automountServiceAccountToken": False,
                "containers": [{"name": "sonda", "image": k.CONFIG["api_image"], "imagePullPolicy": "Never", "command": ["python", "-c", code],
                    "resources": {"requests": {"cpu": "20m", "memory": "32Mi"}, "limits": {"cpu": "100m", "memory": "64Mi"}},
                    "securityContext": {"runAsUser": 1000, "allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True}}]}}
        k.write_json(k.EVIDENCE / (probe_name + ".json"), probe)
        k.kubectl("apply", "-f", "-", data=json.dumps(probe).encode())
        k.kubectl("wait", "--for=jsonpath={.status.phase}=Succeeded", "pod/" + probe_name, "-n", "inudi", "--timeout=45s", timeout=60)
        probe_logs = k.kubectl("logs", probe_name, "-n", "inudi").stdout
        assert b"TCP_POSTGRES_BLOQUEADO" in probe_logs
        (k.EVIDENCE / (probe_name + ".txt")).write_bytes(probe_logs)
        evidence["aislamiento_sonda"] = True

        student, _ = http("/api/v1/alumnos", {"nombres": "Alumno Kubernetes", "apellidos": "Demo Local", "email": "kubernetes." + run_id + "@example.com"}, 201)
        courses, _ = http("/api/v1/cursos")
        payload = {"alumno_id": student["id"], "curso_id": next(course["id"] for course in courses if course["activo"])}
        enrollment, _ = http("/api/v1/matriculas", payload, 201)
        evidence["alumno_creado"] = student
        evidence["matricula_creada"] = enrollment
        before = k.snapshot()
        k.write_json(k.EVIDENCE / ("datos-antes-pod-" + run_id + ".json"), before)
        removed = before_pods[0]["metadata"]
        (k.EVIDENCE / ("log-pod-reemplazado-" + run_id + ".txt")).write_bytes(k.kubectl("logs", removed["name"], "-n", "inudi").stdout)
        start = perf_counter()
        k.kubectl("delete", "pod", removed["name"], "-n", "inudi", "--wait=false")
        during = [http("/api/v1/cursos")[1] for _ in range(10)]
        while perf_counter() - start < 90:
            after = pods()
            if len(after) == 2 and all(ready(p) for p in after) and all(p["metadata"]["uid"] != removed["uid"] for p in after):
                break
            sleep(1)
        else:
            raise AssertionError("No se recuperaron dos replicas saludables en 90 segundos.")
        assert k.snapshot() == before, "La sustitucion de un pod cambio filas/secuencias."
        evidence["reemplazo"] = {"pod_eliminado": removed["name"], "uid_eliminado": removed["uid"],
            "pods_finales": [p["metadata"]["name"] for p in after], "segundos": round(perf_counter() - start, 3),
            "solicitudes_durante": len(during), "datos_y_secuencias_iguales": True}
        k.write_json(k.EVIDENCE / ("pods-despues-" + run_id + ".json"), after)
        assert (k.ROOT / "datos/logs/kubernetes" / (removed["name"] + ".jsonl")).exists()
        restored_enrollment, _ = http("/api/v1/matriculas/" + str(enrollment["id"]))
        assert restored_enrollment == enrollment
        http("/api/v1/matriculas", payload, 409)
        print("Pod reemplazado automaticamente; matricula y secuencias conservadas.", flush=True)

        backup = base_datos.backup()
        destination = "inudi_kubernetes_" + run_id
        restored = base_datos.restore(destination)
        final_snapshot = k.snapshot()
        assert final_snapshot == k.snapshot(destination)
        k.write_json(k.EVIDENCE / ("datos-finales-" + run_id + ".json"), final_snapshot)
        evidence.update(respaldo=backup, restauracion=restored, filas_restauradas={name: len(rows) for name, rows in final_snapshot["tablas"].items()},
            secuencias_restauradas_iguales=True, aprobado=True,
            limite="Un nodo fisico; prueba de sustitucion de pod sin estado. No demuestra perdida del host, escalado ni dashboards del paso 8.")
    except BaseException as error:
        evidence["error"] = repr(error)
        raise
    finally:
        try:
            k.export_state()
        except Exception as export_error:
            evidence["aprobado"] = False
            evidence["error_exportacion"] = repr(export_error)
        k.write_json(k.EVIDENCE / ("verificacion-" + run_id + ".json"), evidence)
        k.write_json(k.EVIDENCE / "verificacion-actual.json", evidence)
    if not evidence["aprobado"]:
        raise RuntimeError("La verificacion no completo su exportacion; revisar la evidencia conservada.")
    print(json.dumps({"aprobado": evidence["aprobado"], "balanceo": evidence["balanceo"], "recuperacion_segundos": evidence["reemplazo"]["segundos"], "filas": evidence["filas_restauradas"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

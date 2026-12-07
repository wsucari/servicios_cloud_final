"""Procesa un corte con Master/2 Workers, publica reportes y reanuda la aplicacion."""

from datetime import datetime, timezone
import base64
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep

sys.dont_write_bytecode = True
import base_datos
import kubernetes_local as k
import cuotas_local as q
sys.path.insert(0, str(k.ROOT / "sistema/analitica"))
from preparar_datos import prepare


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence = {"ejecucion": run_id, "fecha_utc": datetime.now(timezone.utc).isoformat(), "aprobado": False}
    directory = k.ROOT / "datos/analitica" / run_id
    kube = k.node_running()
    started = False
    error = None
    compose = []
    try:
        # Congelar la fuente operacional y no mantener Spark/Kubernetes simultaneos.
        if kube: k.stop()
        else:
            base_datos.backup(); k.run([*base_datos.COMPOSE, "stop", "api"])
        print("Aplicacion pausada; exportando el corte y preparando datos reproducibles.", flush=True)
        manifest = prepare(run_id)
        (directory / "eventos").mkdir()
        q.preparar()
        q.stage_run(run_id)
        (k.ROOT / "tmp/spark").mkdir(parents=True, exist_ok=True)
        env_file = directory / "spark.env"
        env_file.write_text((k.ROOT / "config/spark.env").read_text(encoding="utf-8") + "\nSPARK_RUN=" + run_id + "\n", encoding="utf-8")
        compose = ["docker", "compose", "--env-file", str(env_file), "-f", str(k.ROOT / "infraestructura/spark/compose.yaml")]
        started = True
        k.run([*compose, "up", "-d", "master", "worker-1", "worker-2"])
        deadline = monotonic() + 75
        while True:
            probe = k.run([*compose, "exec", "-T", "master", "python3", "-c",
                "import json,urllib.request; print(json.dumps(json.load(urllib.request.urlopen('http://master:8080/json/'))))"], check=False)
            if probe.returncode == 0:
                state = json.loads(probe.stdout)
                if len([worker for worker in state["workers"] if worker["state"] == "ALIVE"]) == 2: break
            if monotonic() > deadline: raise RuntimeError("No se registraron dos Workers en el plazo previsto.")
            sleep(2)
        k.write_json(directory / "master.json", state)
        print("Master y dos Workers registrados; ejecutando spark-submit.", flush=True)
        k.run([*compose, "up", "-d", "driver"])
        driver = k.run([*compose, "ps", "--all", "--quiet", "driver"]).stdout.decode().strip()
        deadline = monotonic() + 600
        samples = []
        while True:
            status = json.loads(k.run(["docker", "inspect", driver]).stdout)[0]["State"]
            if status["Status"] == "exited": break
            sample = k.run(["docker", "stats", "--no-stream", "--format", "{{json .}}"], timeout=20)
            samples.append([json.loads(line) for line in sample.stdout.splitlines() if line])
            if monotonic() > deadline: raise RuntimeError("spark-submit excedio diez minutos; se conservan los registros.")
            sleep(2)
        k.write_json(directory / "recursos.json", samples)
        assert status["ExitCode"] == 0, status
        q.export_run(run_id)
        execution = json.loads((directory / "salidas/ejecucion.json").read_text(encoding="utf-8"))
        assert execution["aprobado"]
        dags = []
        for event_file in (directory / "eventos").rglob("*"):
            if not event_file.is_file() or event_file.name.startswith("."): continue
            for line in event_file.read_text(encoding="utf-8").splitlines():
                event = json.loads(line)
                if event.get("Event") == "SparkListenerStageSubmitted":
                    info = event["Stage Info"]
                    dags.append({"id": info["Stage ID"], "padres": info["Parent IDs"], "tareas": info["Number of Tasks"], "nombre": info["Stage Name"]})
        assert dags
        k.write_json(directory / "dag.json", dags)
        diagram = ["flowchart LR"]
        for stage in dags:
            diagram.append(f'  S{stage["id"]}["Proceso {stage["id"]}: {stage["tareas"]} tareas"]')
            for parent in stage["padres"]: diagram.append(f'  S{parent} --> S{stage["id"]}')
        (directory / "dag.mmd").write_text("\n".join(diagram) + "\n", encoding="utf-8")
        summary = json.loads((directory / "salidas/operacion/resumen.json").read_text(encoding="utf-8"))
        encoded = base64.b64encode(json.dumps(summary, ensure_ascii=False).encode()).decode()
        entries = base64.b64encode(json.dumps(manifest["fuentes"]["operacion"]).encode()).decode()
        k.sql(f"INSERT INTO analisis_ejecuciones (referencia,fecha_corte,resumen,entradas) VALUES ('{run_id}','{manifest['fecha_corte']}',convert_from(decode('{encoded}','base64'),'UTF8')::jsonb,convert_from(decode('{entries}','base64'),'UTF8')::jsonb)")
        print("Resultados contrastados y reporte del corte publicado en PostgreSQL.", flush=True)
        backup = base_datos.backup()
        restored = base_datos.restore("inudi_analitica_" + run_id.lower())
        assert k.snapshot() == k.snapshot(restored["destino"])
        evidence.update(aprobado=True, fuentes=manifest["fuentes"], application_id=execution["application_id"],
            ejecutores=[executor for executor in execution["ejecutores"] if executor["id"] != "driver"],
            etapas=len(dags), respaldo=backup, restauracion=restored, tablas_secuencias_restauradas_iguales=True)
    except BaseException as caught:
        error = caught; evidence["error"] = repr(caught)
    finally:
        close_errors = []
        if started:
            try:
                logs = k.run([*compose, "logs", "--no-color"]).stdout
                (directory / "contenedores.log").write_bytes(logs)
                k.run([*compose, "stop"])
                q.export_run(run_id)
            except Exception as caught: close_errors.append("Spark: " + repr(caught))
        try:
            if kube: k.start()
            else: k.run([*base_datos.COMPOSE, "up", "-d", "--build", "--wait", "api"])
        except Exception as caught: close_errors.append("Aplicacion: " + repr(caught))
        evidence["errores_cierre"] = close_errors
        evidence["aprobado"] = evidence["aprobado"] and error is None and not close_errors
        evidence["ruta"] = directory.relative_to(k.ROOT).as_posix()
        k.write_json(k.ROOT / "evidencias/analitica" / ("ejecucion-" + run_id + ".json"), evidence)
        k.write_json(k.ROOT / "evidencias/analitica/ejecucion-actual.json", evidence)
    if not evidence["aprobado"]: raise RuntimeError("Procesamiento no completado; revisar la evidencia conservada: " + repr(error) + " " + repr(close_errors))
    print(json.dumps({"aprobado": True, "corte": run_id, "matriculas_publicadas": summary["total_matriculas"],
        "solicitudes_publicadas": summary["total_solicitudes"], "etapas": evidence["etapas"], "aplicacion_reanudada": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()

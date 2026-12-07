"""Comprueba captura real, paneles y recuperacion sin alterar datos de negocio."""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from time import monotonic, sleep, time
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
import monitoreo_local as m
import kubernetes_local as k


def query(expression, port=9090, timestamp=None):
    params = {"query": expression}
    if timestamp is not None: params["time"] = str(timestamp)
    response = m.request(f"http://127.0.0.1:{port}/api/v1/query?" + urllib.parse.urlencode(params))
    assert response["status"] == "success", response
    return response["data"]["result"]


def main():
    identifier = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "aprobado": False}
    directory = k.ROOT / "datos/recuperacion/monitoreo" / identifier
    directory.mkdir(parents=True)
    before = k.snapshot()
    m.wait_ready(3010, "/api/health")
    observations = []
    print("Generando consultas de lectura para verificar contadores y latencia.", flush=True)
    for index in range(60):
        route = ["/api/v1/cursos", "/api/v1/alumnos?limite=5", "/api/v1/matriculas?limite=5", "/api/v1/reportes",
            "/api/v1/alumnos/999999999"][index % 5]
        try:
            with urllib.request.urlopen("http://127.0.0.1:8010" + route, timeout=10) as response:
                status = response.status
        except urllib.error.HTTPError as caught: status = caught.code
        assert status == (404 if index % 5 == 4 else 200)
        observations.append({"ruta": route, "estado": status})
        sleep(.5)
    # Dos scrapes adicionales permiten comparar tasas de histogramas y contadores.
    deadline = monotonic() + 60
    while True:
        targets = m.request("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
        if len(targets) == 6 and all(item["health"] == "up" for item in targets): break
        if monotonic() >= deadline: raise AssertionError(targets)
        sleep(3)
    queries = {
        "replicas": 'sum(up{job="api"})',
        "disponibilidad": 'probe_success{job="disponibilidad"}',
        "cpu": 'rate(inudi_contenedor_cpu_segundos_total{job="api"}[2m])',
        "ram": 'inudi_contenedor_memoria_bytes{job="api"}',
        "base": 'inudi_base_disponible{job="api"}',
        "solicitudes": 'inudi_http_solicitudes_total',
        "latencia_p95": 'histogram_quantile(0.95,sum by(le)(rate(inudi_http_duracion_segundos_bucket[2m])))',
    }
    values = {name: query(expression) for name, expression in queries.items()}
    assert float(values["replicas"][0]["value"][1]) == 2
    assert float(values["disponibilidad"][0]["value"][1]) == 1
    assert all(len(values[name]) == 2 for name in ("cpu", "ram", "base"))
    assert all(float(row["value"][1]) > 0 for row in values["ram"])
    assert all(float(row["value"][1]) == 1 for row in values["base"])
    assert float(values["latencia_p95"][0]["value"][1]) > 0
    assert not any("999999999" in row["metric"].get("ruta", "") for row in values["solicitudes"])
    dashboard = m.request("http://127.0.0.1:3010/api/dashboards/uid/inudi-servicios")
    assert len(dashboard["dashboard"]["panels"]) == 10
    payload = {"from": str(int((time()-300)*1000)), "to": str(int(time()*1000)), "queries": [
        {"refId": "A", "datasource": {"type": "prometheus", "uid": "inudi-prometheus"},
         "expr": 'inudi_contenedor_memoria_bytes{job="api"}', "range": True, "intervalMs": 15000, "maxDataPoints": 100}]}
    req = urllib.request.Request("http://127.0.0.1:3010/api/ds/query", json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as response: backend = json.load(response)
    assert len(backend["results"]["A"]["frames"]) == 2, backend
    negative = k.run([*m.COMPOSE, "exec", "-T", "prometheus", "wget", "-qO-",
        "http://blackbox:9115/probe?module=inudi_ready&target=http%3A%2F%2Fk3d-inudi-server-0%3A30080%2Fno-existe"])
    assert b"probe_success 0" in negative.stdout
    (directory / "sonda-negativa.txt").write_bytes(negative.stdout)
    instant = time()
    historic = query('up{job="api"}', timestamp=instant)
    print("Metricas y paneles correctos; verificando copia completa en volumenes nuevos.", flush=True)
    backup = m.export(resume=False)
    config = m.settings()
    config.update(COMPOSE_PROJECT_NAME="inudi-metricas-copia-" + identifier.lower(), PROMETHEUS_PORT="9091", GRAFANA_PORT="3011",
        PROMETHEUS_VOLUME="inudi-prom-copia-" + identifier.lower(), GRAFANA_VOLUME="inudi-graf-copia-" + identifier.lower())
    env_file = directory / "restauracion.env"
    env_file.write_text("\n".join(key + "=" + value for key, value in config.items()) + "\n", encoding="utf-8", newline="\n")
    compose = ["docker", "compose", "--env-file", env_file, "-f", k.ROOT / "infraestructura/monitoreo/compose.yaml"]
    started = False
    try:
        restored = m.restore_files(k.ROOT / backup["directorio"], config["PROMETHEUS_VOLUME"], config["GRAFANA_VOLUME"])
        evidence["restauracion_archivos"] = json.loads(restored.stdout)
        k.run([*compose, "up", "-d"]); started = True
        m.credentials(compose)
        m.wait_ready(9091, "/-/ready"); m.wait_ready(3011, "/api/health")
        assert query('up{job="api"}', port=9091, timestamp=instant) == historic
        copied_dashboard = m.request("http://127.0.0.1:3011/api/dashboards/uid/inudi-servicios")
        assert copied_dashboard["dashboard"] == dashboard["dashboard"]
        evidence.update(historial_recuperado_igual=True, dashboard_recuperado_igual=True,
            respaldo=backup, instante_historico=instant, muestra_historica=historic)
    finally:
        if started:
            (directory / "contenedores.log").write_bytes(k.run([*compose, "logs", "--no-color"]).stdout)
            k.run([*compose, "stop"])
            copy = directory / "copia-final"; copy.mkdir()
            m.helper("exportar", copy, config["PROMETHEUS_VOLUME"], config["GRAFANA_VOLUME"])
        m.start()
    assert k.snapshot() == before
    evidence.update(aprobado=True, consultas_lectura=observations, valores_prometheus=values,
        objetivos=[{"etiquetas": row["labels"], "salud": row["health"], "url": row["scrapeUrl"]} for row in targets],
        paneles=10, consulta_grafana_dos_series=True, prueba_sonda_negativa=True,
        datos_secuencias_negocio_sin_cambios=True, copia_exportada_detenida=True,
        directorio=directory.relative_to(k.ROOT).as_posix())
    k.write_json(k.ROOT / "evidencias/monitoreo" / ("verificacion-" + identifier + ".json"), evidence)
    k.write_json(k.ROOT / "evidencias/monitoreo/verificacion-actual.json", evidence)
    print(json.dumps({"aprobado": True, "objetivos": 6, "paneles": 10, "historial_y_dashboard_restaurados": True}), flush=True)


if __name__ == "__main__": main()

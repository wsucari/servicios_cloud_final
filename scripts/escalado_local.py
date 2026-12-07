"""Controlador acotado por trafico Prometheus; no es HPA ni servicio residente."""

import argparse
import ctypes
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
from time import monotonic, sleep
import urllib.parse

sys.dont_write_bytecode = True
import kubernetes_local as k
import monitoreo_local as m

CONFIG_PATH = k.ROOT / "config/pruebas/carga.json"


class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), *[(name, ctypes.c_ulonglong) for name in
        ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")]]


def windows_memory():
    status = MemoryStatus(); status.length = ctypes.sizeof(status)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return round(status.available / 1024**2, 2)


def query(expression):
    response = m.request("http://127.0.0.1:9090/api/v1/query?" + urllib.parse.urlencode({"query": expression}))
    assert response["status"] == "success"
    return response["data"]["result"]


class Controller:
    def __init__(self, config, directory):
        self.config = config; self.directory = directory
        self.high_since = None; self.low_since = None; self.last_change = -math.inf
        self.decisions = []

    def step(self, desired, free_mib, node_mib):
        now = monotonic(); row = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "replicas": desired,
            "windows_libre_mib": free_mib, "nodo_mib": node_mib, "accion": "mantener"}
        try:
            values = query('sum(rate(inudi_http_solicitudes_total{metodo="GET",ruta=~"/api/v1/.*"}[1m]))')
            age = query('max(time()-timestamp(up{job="api"}))')
            if not values or not age or float(age[0]["value"][1]) > 30: raise ValueError("Metricas ausentes o antiguas")
            rate = float(values[0]["value"][1]); assert math.isfinite(rate)
            row["solicitudes_por_segundo"] = rate
            self.high_since = (self.high_since or now) if rate > self.config["subir_sobre_rps"] else None
            self.low_since = (self.low_since or now) if rate < self.config["bajar_bajo_rps"] else None
            wanted = desired
            if now - self.last_change >= self.config["enfriamiento_segundos"]:
                if self.high_since and now-self.high_since >= self.config["subir_durante_segundos"] and desired < self.config["replicas_maximas"]:
                    if free_mib >= self.config["memoria_libre_para_escalar_mib"] and node_mib < self.config["memoria_nodo_maxima_mib"]:
                        wanted = desired + 1
                    else: row["motivo"] = "sin_margen_para_crecer"
                elif self.low_since and now-self.low_since >= self.config["bajar_durante_segundos"] and desired > self.config["replicas_minimas"]:
                    wanted = desired - 1
            if wanted != desired:
                pods = k.get("pods")
                for pod in pods["items"]:
                    if pod["metadata"].get("labels", {}).get("app") == "matriculas":
                        name = pod["metadata"]["name"]
                        (self.directory / ("log-antes-escalar-" + name + ".txt")).write_bytes(k.kubectl("logs", name, "-n", "inudi", check=False).stdout)
                k.kubectl("scale", "deployment/matriculas", "-n", "inudi", "--replicas=" + str(wanted))
                self.last_change = now
                row.update(accion="escalar", destino=wanted, motivo="trafico_alto" if wanted > desired else "trafico_bajo")
                self.decisions.append(row)
                print(json.dumps(row), flush=True)
        except Exception as error:
            self.high_since = self.low_since = None
            row["motivo"] = "sin_decision: " + repr(error)
        with (self.directory / "controlador.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row) + "\n")
        return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--segundos", type=int, default=300)
    args = parser.parse_args(); assert 10 <= args.segundos <= 3600
    from probar_carga_local import sample
    directory = k.ROOT / "evidencias/carga" / datetime.now(timezone.utc).strftime("controlador-%Y%m%dT%H%M%S%fZ")
    directory.mkdir(parents=True)
    config = json.loads(CONFIG_PATH.read_text()); controller = Controller(config, directory)
    deadline = monotonic() + args.segundos
    while monotonic() < deadline:
        state = sample("controlador", directory)
        if state["windows_libre_mib"] < config["memoria_libre_minima_mib"] or state["nodo_mib"] > config["memoria_nodo_maxima_mib"]:
            raise RuntimeError("Fuera del margen de memoria; controlador detenido.")
        controller.step(state["deseadas"], state["windows_libre_mib"], state["nodo_mib"])
        sleep(config["intervalo_muestreo_segundos"])


if __name__ == "__main__": main()

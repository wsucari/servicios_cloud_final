"""Metricas sin identificadores de alumnos y con cardinalidad acotada."""

from contextlib import asynccontextmanager
import os
from pathlib import Path

from prometheus_client import Counter, Gauge, Histogram, REGISTRY, start_http_server
from prometheus_client.core import CounterMetricFamily, GaugeMetricFamily

REQUESTS = Counter("inudi_http_solicitudes", "Solicitudes atendidas", ["metodo", "ruta", "estado"])
DURATION = Histogram("inudi_http_duracion_segundos", "Duracion hasta generar la respuesta", ["metodo", "ruta"],
    buckets=(.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5, 10))
DATABASE = Gauge("inudi_base_disponible", "Resultado de la ultima comprobacion de base de datos")


class CgroupCollector:
    def collect(self):
        root = Path("/sys/fs/cgroup")
        try:
            cpu = dict(line.split() for line in (root / "cpu.stat").read_text().splitlines())
            yield CounterMetricFamily("inudi_contenedor_cpu_segundos", "CPU acumulada del contenedor", value=int(cpu["usage_usec"]) / 1e6)
            yield GaugeMetricFamily("inudi_contenedor_memoria_bytes", "Memoria cgroup del contenedor", value=int((root / "memory.current").read_text()))
            limit = (root / "memory.max").read_text().strip()
            if limit != "max": yield GaugeMetricFamily("inudi_contenedor_memoria_limite_bytes", "Limite RAM del contenedor", value=int(limit))
        except (OSError, ValueError, KeyError):
            return


REGISTRY.register(CgroupCollector())


@asynccontextmanager
async def lifespan(app):
    server, thread = start_http_server(int(os.getenv("METRICS_PORT", "9000")), addr="0.0.0.0")
    try:
        yield
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=3)


def record(request, status, seconds):
    if request.url.path in {"/health", "/ready"}: return
    route = request.scope.get("route")
    label = getattr(route, "path", "sin_coincidencia")
    if label.startswith("/assets"): label = "/assets/*"
    REQUESTS.labels(request.method, label, str(status)).inc()
    DURATION.labels(request.method, label).observe(seconds)

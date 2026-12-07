"""Actualizacion documental de la sesion; siempre UTF-8 explicito."""
from pathlib import Path


def edit(name, pairs):
    path = Path(name); text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text and new not in text: raise ValueError((name, old))
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8", newline="\n")


def append(name, text):
    path = Path(name); old = path.read_text(encoding="utf-8")
    if text not in old: path.write_text(old.rstrip() + "\n\n" + text + "\n", encoding="utf-8", newline="\n")


edit("README.md", [
    ("**Siguiente: paso 7, monitoreo.** Monitoreo, escalado, pruebas completas de carga/fallo e informe siguen pendientes.", "**Paso 7 configurado y probado por API:** Prometheus/Grafana, seis objetivos, diez paneles e historial restaurado. [Abrir seguimiento](http://127.0.0.1:3010/d/inudi-servicios/inudi?kiosk). **Siguiente: paso 8, carga/escalado/fallo.** Inspección visual/capturas del panel y entregables pendientes."),
    ("| [Analítica y reportes](docs/ANALITICA_Y_REPORTES.md)", "| [Monitoreo](docs/MONITOREO_LOCAL.md) | Métricas, recursos medidos, paneles y recuperación. |\n| [Analítica y reportes](docs/ANALITICA_Y_REPORTES.md)"),
    ("Pasos 0 a 6 terminados. Continúa monitoreo, luego pruebas completas de escala/fallo y entregables.", "Pasos 0 a 7 implementados y probados funcionalmente. Continúan carga/escalado/fallo y entregables; la inspección visual del panel sigue pendiente."),
    ("La pila completa todavía no está integrada ni dimensionada mediante pruebas.", "Aplicación más monitoreo medidos en unos 902 MiB entre contenedores; Spark funciona por turnos, con aplicación y seguimiento pausados. No se probó la pila simultánea completa ni capacidad máxima."),
])
edit("docs/PLAN_DE_TRABAJO.md", [
    ("**Pasos 0 a 6 terminados; siguiente: paso 7, Prometheus y Grafana.**", "**Pasos 0 a 7 implementados y probados funcionalmente; siguiente: paso 8, carga/escalado/fallo.** [Seguimiento](MONITOREO_LOCAL.md): seis objetivos, diez paneles y restauración comprobados. Inspección visual/capturas pendientes por interrupción del acceso al navegador."),
    ("| 7 | Prometheus y Grafana locales | Pendiente | CPU, RAM, latencia y disponibilidad visibles. |", "| 7 | Prometheus y Grafana locales | Implementado y probado por API | CPU/RAM, latencia, sonda e historial recuperado. Revisión visual/capturas pendientes. |"),
    ("Los pasos 0 a 6 completados no significan que toda la rúbrica esté cubierta: faltan monitoreo, escalado, pruebas integradas y entregables.", "Los pasos 0 a 7 implementados no significan que toda la rúbrica esté cubierta: faltan revisión visual/capturas de seguimiento, escalado, pruebas integradas y entregables."),
    ("## Paso 7. Monitoreo local", "## Paso 7. Monitoreo local - implementado y probado por API"),
    ("Criterio de salida: métricas almacenadas en TSDB y dashboards con actividad real del prototipo.", "TSDB con muestras, seis objetivos y diez paneles aprovisionados. Consulta real desde Grafana y recuperación del historial/panel comprobadas. [Evidencias y límites](MONITOREO_LOCAL.md). Inspección visual y capturas pendientes: la herramienta de navegador detuvo el acceso."),
])
path = Path("docs/PLAN_DE_TRABAJO.md"); text = path.read_text(encoding="utf-8"); start = text.index("## Paso 7."); end = text.index("## Paso 8."); text = text[:start] + text[start:end].replace("- [ ]", "- [x]") + text[end:]; path.write_text(text, encoding="utf-8", newline="\n")
edit("docs/REQUISITOS_Y_RUBRICA.md", [
    ("pasos 0 a 6 implementados: pantallas, integridad, recuperación, Kubernetes y Spark/reportes probados. Faltan monitoreo, escalado, pruebas integradas y entregables.", "pasos 0 a 7 implementados: pantallas, integridad, recuperación, Kubernetes, Spark/reportes y monitoreo probado por API. Faltan revisión visual/capturas de seguimiento, escalado, pruebas integradas y entregables."),
    ("| R07 | Monitoreo mediante TSDB y dashboards de CPU, RAM, latencia y disponibilidad | Configuraciones y capturas de métricas reales del prototipo. | Pendiente |", "| R07 | Monitoreo mediante TSDB y dashboards de CPU, RAM, latencia y disponibilidad | [Seis objetivos y diez paneles](MONITOREO_LOCAL.md); CPU/RAM por réplica, p95, sonda, consulta Grafana y restauración histórica iguales. | Implementado y probado por API; inspección visual/capturas pendientes |"),
    ("Monitoreo y entregables finales pendientes.", "Monitoreo, paneles y archivos completos del historial incorporados; inspección visual y entregables finales pendientes."),
])
edit("docs/CONFIGURACION.md", [
    ("API 0.5.0", "API 0.6.0"), ("inudi-matriculas-api:0.5.0", "inudi-matriculas-api:0.6.0"),
    ("| Métricas | Prometheus y exportadores locales | Versiones, objetivos, consultas y retención. |", "| Métricas | Prometheus 3.16.0, Blackbox 0.30.0 y prometheus-client 0.26.0 | Scrape 15 s/timeout 5 s; seis objetivos, TSDB y restauración probados. |"),
    ("| Dashboards | Grafana local | Versión, fuente de datos, paneles y acceso. |", "| Dashboards | Grafana OSS 13.3.2 | Diez paneles; consulta de dos series por API probada, revisión visual pendiente. |"),
    ("Monitoreo y pila conjunta siguen pendientes de dimensionamiento.", "Aplicación más monitoreo medidos conjuntamente; Spark por turnos, sin probar la pila simultánea completa."),
    ("Los logs propios de la aplicación siguen activos; Prometheus/Grafana todavía no están implementados.", "Los logs propios siguen activos; el paso 7 añade instrumentación prometheus-client independiente de la telemetría nativa deshabilitada."),
])
append("docs/CONFIGURACION.md", "## Monitoreo desde el paso 7\n\nConfiguración e imágenes fijadas en `config/monitoreo/`, Compose/RBAC en `infraestructura/monitoreo/`. Prometheus 0.30 CPU/192 MiB/80 PIDs; Grafana 0.50 CPU/256 MiB/100 PIDs; Blackbox 0.10 CPU/32 MiB/40 PIDs. APIs conservan cuotas. Entradas loopback 9090/3010; métricas API 9000 interno. Scrape 15 s/timeout 5 s, retención 24 h/128 MB de bloques y WAL 16 MB; no es cuota dura de disco. TLS verificado y RBAC de lectura; token regenerable en tmpfs, sin archivo host. Viewer en loopback, versiones ocultas, credenciales ficticias en local.env. Inicio/cierre Kubernetes y sincronizador exportan TSDB/WAL y SQLite con servicios detenidos; Spark pausa seguimiento. [Comandos, recursos, pruebas y límites](MONITOREO_LOCAL.md).")
edit("docs/ARQUITECTURA.md", [
    ("Pasos 0 a 6 implementados", "Pasos 0 a 7 implementados"),
    ("La pila completa con monitoreo sigue pendiente de dimensionamiento integrado.", "Aplicación más monitoreo medidos; Spark por turnos y pila simultánea completa no probada."),
    ("Dashboards y despliegue externo no están implementados.", "Prometheus/Grafana/Blackbox implementados; despliegue externo fuera del alcance."),
    ("Prometheus/Grafana siguen pendientes.", "Prometheus/Grafana están implementados; Spark pausa también seguimiento."),
])
append("docs/ARQUITECTURA.md", "## Seguimiento implementado\n\nPrometheus/Grafana/Blackbox en Compose con cuotas, junto a Kubernetes/PostgreSQL. Descubrimiento de pods por RBAC de lectura y recolección individual vía proxy Kubernetes/TLS del puerto 9000; no se usa una dirección balanceada como única réplica. API expone contadores/histogramas y cgroup sin alumnos/correos/IDs de URL. Blackbox comprueba NodePort `/ready` y conexión SQL; Grafana consulta Prometheus. Solo entradas loopback 9090/3010.\n\nTSDB/WAL y SQLite se archivan completos con servicios detenidos; copia nueva con historial y panel iguales, exportada y detenida. Inicio/cierre Kubernetes y sincronizador integran respaldo; Spark pausa seguimiento. Fallar el inicio del seguimiento no detiene una aplicación Kubernetes saludable. [Pruebas y límites](MONITOREO_LOCAL.md). No se instrumentó continuamente Windows/PostgreSQL/Spark ni se implementó alertado/escalado en este paso.")
edit("docs/ESPECIFICACIONES.md", [
    ("Pasos 0 a 6:", "Pasos 0 a 7:"),
    ("1. Integrar monitoreo con capacidad medida; el procesamiento analítico actual pausa temporalmente la aplicación para respetar recursos.", "1. Completar revisión visual/capturas de seguimiento; monitoreo ya está implementado y probado por API, con recursos medidos."),
])
append("docs/ESPECIFICACIONES.md", "## Seguimiento operativo\n\nSolicitudes, respuesta, latencia, CPU/RAM por réplica y comprobación de disponibilidad. Prometheus conserva series y Grafana tiene diez paneles con consulta validada por API. Exportación íntegra y recuperación independiente del historial/panel comprobadas. [Alcance y límites](MONITOREO_LOCAL.md); no completa carga/escalado/fallo del paso 8.")
append("docs/INDICE_INFORME.md", "- Seguimiento de servicios: alcance de CPU/RAM, indicadores, retención, recursos observados, restauración histórica y resultados de consultas. Incorporar capturas tras verificarlas visualmente.")
edit("docs/KUBERNETES_LOCAL.md", [("0.5.0", "0.6.0"), ("Prometheus/Grafana y la pila simultánea siguen pendientes; continúa el paso 7.", "Prometheus/Grafana funcionan junto a la aplicación con recursos medidos; Spark los pausa durante el cálculo. La pila simultánea completa no está probada; continúa el paso 8. Ver [Monitoreo](MONITOREO_LOCAL.md).")])
append("docs/ANALITICA_Y_REPORTES.md", "Actualización del paso 7: Prometheus/Grafana ya están configurados y probados por API. El cierre/inicio Kubernetes pausa, exporta y reanuda también el seguimiento; Spark conserva su operación por turnos. [Monitoreo](MONITOREO_LOCAL.md). Inspección visual/capturas del panel pendientes.")
append("docs/SINCRONIZACION.md", "Desde el paso 7 el sincronizador también exporta TSDB/WAL y Grafana/SQLite completos mediante `monitoreo_local.py exportar`, con servicios detenidos y reanudación posterior. Versiona archivos comprimidos y manifiestos, sin ignorar archivos grandes ni depender solo de volúmenes. El respaldo y su restauración independiente están [comprobados](MONITOREO_LOCAL.md).")
append("docs/TECNOLOGIA_Y_LINEAMIENTOS.md", "Actualización paso 7: [Prometheus/Grafana/Blackbox](MONITOREO_LOCAL.md) implementados y probados por API, con aplicación y seguimiento medidos conjuntamente. Spark sigue por turnos; carga/escalado/fallo integrados pendientes. Inspección visual del panel no realizada por la limitación de acceso al navegador.")
append("sistema/README.md", "Paso 7: instrumentación Prometheus en puerto interno 9000 por API, sin añadir notas/metadatos a las pantallas. [Seguimiento](../docs/MONITOREO_LOCAL.md) de seis objetivos y diez paneles, consulta real y recuperación verificadas por API; inspección visual pendiente. Continúa paso 8. No hubo cambios de datos de negocio.")
append("infraestructura/README.md", "`monitoreo/compose.yaml` y `acceso-kubernetes.yaml`: Prometheus/Grafana/Blackbox con cuotas y RBAC de lectura. TLS y recogida individual de API; puertos host loopback 9090/3010. [Operación, recuperación y recursos](../docs/MONITOREO_LOCAL.md). No hay socket Docker montado en servicios de seguimiento.")
append("scripts/README.md", "## Operación de seguimiento\n\n- `monitoreo_local.py`: iniciar/detener/exportar/estado/restaurar; integra cuotas, descubrimiento y credencial en tmpfs. Archiva todo TSDB/WAL y SQLite con servicios detenidos; reanuda si correspondía.\n- `archivo_monitoreo.py`: auxiliar sin red para archivo completo comprimido y restauración en volúmenes nuevos, SHA por archivo.\n- `verificar_monitoreo.py`: 60 lecturas, seis objetivos, diez paneles, consulta Grafana y recuperación de historial/panel, exportando también la copia final. No crea alumnos/matrículas.\n\nEl sincronizador incluye el respaldo de seguimiento y el cierre general lo detiene. [Detalle](../docs/MONITOREO_LOCAL.md).")
append("datos/README.md", "`respaldos/monitoreo/<fecha>/` conserva íntegros TSDB/WAL y SQLite en archivo gzip, manifiesto SHA y logs, con servicios detenidos al copiar. `recuperacion/monitoreo/<ejecucion>/` conserva perfil de copia, evidencia y archivo final de la copia. Volúmenes son datos activos, no su única copia necesaria. Restauración de cada archivo y consulta histórica verificadas. [Monitoreo](../docs/MONITOREO_LOCAL.md).")
append("evidencias/README.md", "`monitoreo/` conserva objetivos, consultas, restauración histórica/panel, recursos y revisión final; `local/etapa-07-*.txt` incluye arranques, errores y cierre/reinicio. Inspección visual/capturas no realizadas: [motivo](monitoreo/revision-visual.json). No se fabrican imágenes; API Grafana y consultas reales sí están verificadas.")
append("docs/MONITOREO_LOCAL.md", "La [parada/reanudación integrada](../evidencias/local/etapa-07-cierre-reinicio.txt) terminó correctamente. La [revisión visual](../evidencias/monitoreo/revision-visual.json) quedó pendiente: navegador integrado no disponible y control nativo detenido al no poder determinar con certeza la URL de Chrome. No se realizaron acciones UI posteriores ni se afirma contar con capturas del panel.")

"""Estimación documental reproducible. No usa Docker ni aprovisiona servicios."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datos/diseno"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"), parse_float=D)


def number(value):
    return float(value) if isinstance(value, D) else value


def save(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=number) + "\n", encoding="utf-8")


def price(file, meter, unit, product=None, tier=0):
    data = read("tmp/diseno/" + file)
    pages = data.get("paginas", [data])
    rows = [row for page in pages for row in page.get("respuesta", page).get("Items", [])]
    found = [row for row in rows if row["armRegionName"] in ("eastus", "Global") and row["meterName"] == meter and row["unitOfMeasure"] == unit
             and row["tierMinimumUnits"] == tier and (not product or row["productName"] == product)]
    assert len(found) == 1, (file, meter, len(found))
    row = found[0]
    assert row["currencyCode"] == "USD" and row["type"] == "Consumption"
    assert row["armRegionName"] in ("eastus", "Global")
    selected.append({"archivo": "tmp/diseno/" + file, "meterId": row["meterId"], "medidor": meter,
                     "producto": row["productName"], "precio": row["retailPrice"], "unidad": unit,
                     "tramo_desde": tier, "vigente_desde": row["effectiveStartDate"], "region": row["armRegionName"]})
    return D(str(row["retailPrice"]))


def table(headers, rows):
    return "| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |\n" + "".join(
        "| " + " | ".join(str(cell) for cell in row) + " |\n" for row in rows)


def money(n):
    return f"{n:,.2f}"


def main():
    selected.clear()
    OUT.mkdir(parents=True, exist_ok=True)
    s = read("config/diseno/escenario.json")
    assert s["meses"] == 36, "Este escenario compara 36 meses; ampliar requiere revisar renovaciones y crecimiento."
    w, c, e, o, cloud = [s[k] for k in ("carga", "capacidad", "energia", "operacion", "cloud")]
    assert (c["nodos"], c["vcpu_nodo"], c["ram_gib_nodo"]) == (3, 8, 32), "Revisar SKU, distribución y failover antes de cambiar la topología."
    g = 1 + w["crecimiento_anual"]
    end = g ** 3
    peak = w["rps_pico_inicial"] * end
    cpu_api = peak * w["cpu_segundos_solicitud"] / w["utilizacion_cpu_objetivo"]
    logs = w["rps_promedio_inicial"] * end * 86400 * w["retencion_logs_dias"] * w["log_kib_solicitud"] / D(1024**2)
    students = w["alumnos_iniciales"] + sum(w["alumnos_nuevos_anio"] * g ** y for y in range(3))
    enrollments = w["matriculas_iniciales"] + sum(w["matriculas_nuevas_anio"] * g ** y for y in range(3))
    db = (students * w["alumno_kib"] + enrollments * w["matricula_kib"]) * w["factor_indices_otros"] / D(1024**2)
    normal_cpu = sum(x["cantidad"] * x["cpu"] for x in s["servicios"])
    normal_ram = sum(x["cantidad"] * x["ram_gib"] for x in s["servicios"])
    # Después de perder un host: dos PG y dos control/sistema; API y seguimiento reubicados; Spark pausado.
    degraded_cpu = sum(x["cantidad"] * x["cpu"] if x["nombre"] in ("API", "Seguimiento") else 2 * x["cpu"]
                       for x in s["servicios"] if not x["nombre"].startswith("Spark"))
    degraded_ram = sum(x["cantidad"] * x["ram_gib"] if x["nombre"] in ("API", "Seguimiento") else 2 * x["ram_gib"]
                       for x in s["servicios"] if not x["nombre"].startswith("Spark"))
    backup = (4 * 50 + 26 * 10 + 30 * 2 + 12 * 50) * D("1.2")
    avg = sum(x["cantidad"] * x["medio_w"] for x in e["equipos"])
    power_peak = sum(x["cantidad"] * x["pico_w"] for x in e["equipos"])
    ups_w = power_peak * (1 + e["margen_potencia"])
    ups_va = ups_w / e["factor_potencia_carga"]
    battery_wh = D(power_peak * e["autonomia_objetivo_min"]) / 60 / (e["inversor_bateria_eficiencia"] * e["descarga_util"] * e["factor_envejecimiento"])
    cooling_peak = (power_peak / e["eficiencia_ups"] + e["iluminacion_w"] + e["envolvente_termica_w"]) * (1 + e["margen_potencia"]) * D("3.412142")
    cooling_avg = (avg / e["eficiencia_ups"] + e["iluminacion_w"] + e["envolvente_termica_w"]) / e["cop_climatizacion"]
    facility = avg / e["eficiencia_ups"] + e["iluminacion_w"] + cooling_avg
    kwh = facility / 1000 * s["horas_mes"]
    capacity = {"crecimiento_fin_mes_36": end, "pico_rps_fin": peak, "api_cpu_requerida_supuesto": cpu_api,
        "logs_gib_fin": logs, "bd_gib_estimados_fin": db, "alumnos_fin": students, "matriculas_fin": enrollments,
        "normal_cpu": normal_cpu, "normal_ram_gib": normal_ram, "degradado_cpu": degraded_cpu, "degradado_ram_gib": degraded_ram,
        "backup_gib_con_margen": backup, "it_medio_w": avg, "it_pico_w": power_peak,
        "ups_requerido_w_por_ruta": ups_w, "ups_requerido_va_por_ruta": ups_va,
        "bateria_wh_por_ruta_teorica": battery_wh, "frio_btu_h_requerido": cooling_peak,
        "instalacion_media_w": facility, "pue_estimado": facility / avg, "energia_kwh_mes": kwh,
        "wan_pico_mbps": peak * w["respuesta_kib"] * 1024 * 8 * (1 + w["sobrecarga_red"]) / D(10**6),
        "restaurar_100_gib_horas_70_mbps": D(100 * 1024**3 * 8) / (c["isp_mbps"] * c["fraccion_wan_util"] * 10**6) / 3600}
    # Comprobaciones dimensionales/capacidad; no son pruebas de rendimiento ni de disponibilidad.
    assert normal_cpu <= c["nodos"] * c["vcpu_nodo"] and normal_ram <= c["nodos"] * c["ram_gib_nodo"]
    assert degraded_cpu <= (c["nodos"] - 1) * c["vcpu_nodo"] and degraded_ram <= (c["nodos"] - 1) * c["ram_gib_nodo"]
    assert cpu_api < D("4.5") and logs < c["logs_gib"] and db < c["bd_gib_replica"]
    assert backup < c["backup_gib"] and ups_w < e["ups_w_unidad"] and ups_va < e["ups_va_unidad"]
    assert cooling_peak < e["hvac_btu_h_unidad"] and capacity["wan_pico_mbps"] < c["isp_mbps"] * c["fraccion_wan_util"]
    # Todos los servicios caben también por nodo: PG/control/sistema/API base 4 CPU, 15 GiB.
    placements = [(D("6.5"), 29, 170), (D("6"), 27, 170), (D("5"), 19, 190)]
    assert sum(x[0] for x in placements) == normal_cpu and sum(x[1] for x in placements) == normal_ram
    assert all(cpu <= c["vcpu_nodo"] and ram <= c["ram_gib_nodo"] and disk < c["datos_gib_nodo"] for cpu, ram, disk in placements)
    capacity["distribucion_normal_cpu_ram_datos_gib"] = placements
    save("dimensionamiento.json", capacity)

    vm = price("azure-vm-precios.json", "D8s v5", "1 Hour", "Virtual Machines Dsv5 Series")
    disk = price("azure-disco_p15.json", "P15 LRS Disk", "1/Month")
    os_disk = price("azure-disco_os.json", "E6 LRS Disk", "1/Month")
    os_io = price("azure-disco_os.json", "E6 LRS Disk Operations", "10K")
    blob = price("azure-blob-hot.json", "Hot GRS Data Stored", "1 GB/Month")
    write = price("azure-blob-hot.json", "Hot GRS Write Operations", "10K")
    read_op = price("azure-blob-hot.json", "Hot Read Operations", "10K")
    lb = price("azure-lb.json", "Standard Included LB Rules and Outbound Rules", "1 Hour", "Load Balancer")
    lb_gb = price("azure-lb.json", "Standard Data Processed", "1 GB", "Load Balancer")
    nat = price("azure-nat.json", "Standard Gateway", "1 Hour", "NAT Gateway")
    nat_gb = price("azure-nat.json", "Standard Data Processed", "1 GB", "NAT Gateway")
    ip = price("azure-red.json", "Standard IPv4 Static Public IP", "1 Hour", "IP Addresses")
    egress = price("azure-bandwidth.json", "Standard Data Transfer Out", "1 GB", "Rtn Preference: MGN", tier=100)
    save("precios_seleccionados.json", selected)

    capex_rows = [{**x, "total": x["cantidad"] * x["unitario"]} for x in s["capex"]]
    base = sum(x["total"] for x in capex_rows)
    contingency = base * o["contingencia_capex"]
    setup_physical = o["instalacion_horas_fisico"] * o["mano_obra_usd_hora"]
    upfront_physical = base + contingency + setup_physical
    setup_cloud = o["instalacion_horas_cloud"] * o["mano_obra_usd_hora"]
    common_labor = o["administracion_horas_mes_ambos"] * o["mano_obra_usd_hora"]
    cloud_fixed = common_labor + o["dns_dominio_mes_ambos"] + cloud["soporte_incidentes_usd_mes_ambos"]
    physical_lines = {
        "Electricidad y climatización": kwh * e["electricidad_usd_kwh"],
        "Dos conexiones empresariales": o["isp_fisico_mes"],
        "Espacio propio (costo de oportunidad)": o["espacio_fisico_mes"],
        "Custodia externa, energía y red del segundo NAS": o["custodia_backup_remoto_mes"],
        "Pruebas del generador y combustible": o["generador_prueba_combustible_mes"],
        "Administración común": common_labor,
        "Administración física adicional": o["administracion_extra_fisico_horas_mes"] * o["mano_obra_usd_hora"],
        "Mantenimiento y piezas (5 % del CAPEX base/año)": base * o["mantenimiento_fraccion_capex_anual"] / 12,
        "Dominio/DNS": o["dns_dominio_mes_ambos"],
        "Reserva de incidentes, sin contrato 24x7": cloud["soporte_incidentes_usd_mes_ambos"]}
    months = []
    cum_p, cum_c = upfront_physical, setup_cloud
    for m in range(1, s["meses"] + 1):
        factor = g ** ((m - 1) // 12)
        requests = w["rps_promedio_inicial"] * factor * s["horas_mes"] * 3600
        network = (requests * w["respuesta_kib"] * 1024 / D(10**9) + w["estaticos_gb_mes_inicial"] * factor) * (1 + w["sobrecarga_red"])
        # 100 GiB/mes equivale a un ensayo de restauración completo mensual como promedio.
        nat_data = cloud["salida_actualizaciones_gb_mes"] + cloud["restauracion_backup_gib_mes_promedio"] * D(1024**3) / D(10**9)
        lines = {
            "3 VM Linux D8s_v5, 24x7": c["nodos"] * s["horas_mes"] * vm,
            "3 discos datos P15, 256 GiB": c["nodos"] * disk,
            "3 discos OS E6, 64 GiB": c["nodos"] * os_disk,
            "Operaciones discos OS": c["nodos"] * cloud["io_os_operaciones_mes_por_disco"] / D(10000) * os_io,
            "Backup Hot GRS 2048 GiB": c["backup_gib"] * blob,
            "Operaciones backup": cloud["blob_escrituras_mes"] / D(10000) * write + cloud["blob_lecturas_mes"] / D(10000) * read_op,
            "Georreplicación backup (reserva de tarifa)": cloud["blob_georreplicacion_gib_mes"] * cloud["georreplicacion_usd_gib_reserva"],
            "Balanceador hasta cinco reglas": s["horas_mes"] * lb + network * lb_gb,
            "3 NAT Standard zonales": cloud["nat_gateways"] * s["horas_mes"] * nat + nat_data * nat_gb,
            "4 IPv4 públicas Standard": cloud["ip_publicas"] * s["horas_mes"] * ip,
            "Salida Internet tras 100 GB/mes": max(D(0), network - 100) * egress,
            "Transferencia entre zonas, misma VNet/región": cloud["transferencia_az_gb_mes_reserva"] * cloud["transferencia_az_usd_gb_reserva"],
            "Administración común": common_labor,
            "Dominio/DNS": o["dns_dominio_mes_ambos"],
            "Reserva de incidentes, sin contrato 24x7": cloud["soporte_incidentes_usd_mes_ambos"]}
        physical = sum(physical_lines.values())
        battery = o["baterias_recambio_usd"] if m == o["baterias_recambio_mes"] else D(0)
        cost_cloud = sum(lines.values())
        cum_p += physical + battery
        cum_c += cost_cloud
        months.append({"mes": m, "solicitudes": requests, "egreso_gb": network, "fisico_recurrente": physical,
                       "baterias": battery, "cloud_recurrente": cost_cloud, "fisico_acumulado": cum_p,
                       "cloud_acumulado": cum_c, "lineas_cloud": lines})
    result = {"fecha": s["fecha"], "moneda": s["moneda"], "meses": s["meses"], "horas_por_mes": s["horas_mes"],
        "capex_base": base, "contingencia": contingency, "instalacion_fisica": setup_physical,
        "inversion_inicial_fisico": upfront_physical, "inversion_inicial_cloud": setup_cloud,
        "fisico_opex_mensual": sum(physical_lines.values()), "fisico_baterias": o["baterias_recambio_usd"],
        "tco_fisico": cum_p, "tco_cloud": cum_c, "diferencia_fisico_menos_cloud": cum_p - cum_c,
        "cruce_meses": [x["mes"] for x in months if x["fisico_acumulado"] <= x["cloud_acumulado"]][:1],
        "lineas_capex": capex_rows, "lineas_fisico_mensual": physical_lines, "meses_detalle": months,
        "sensibilidad": {
            "fisico_capex_menos_30_pct": cum_p - (base + contingency) * D("0.3") - base * D("0.3") * o["mantenimiento_fraccion_capex_anual"] * 3,
            "fisico_capex_mas_30_pct": cum_p + (base + contingency) * D("0.3") + base * D("0.3") * o["mantenimiento_fraccion_capex_anual"] * 3,
            "fisico_electricidad_012": cum_p + (o["electricidad_baja"] - e["electricidad_usd_kwh"]) * kwh * 36,
            "fisico_electricidad_025": cum_p + (o["electricidad_alta"] - e["electricidad_usd_kwh"]) * kwh * 36,
            "cloud_consumo_menos_20_pct": setup_cloud + sum((x["cloud_recurrente"] - cloud_fixed) * D("0.8") + cloud_fixed for x in months),
            "cloud_consumo_mas_20_pct": setup_cloud + sum((x["cloud_recurrente"] - cloud_fixed) * D("1.2") + cloud_fixed for x in months),
            "cloud_si_az_costase_002_usd_gb": cum_c + 36 * cloud["transferencia_az_gb_mes_reserva"] * D("0.02")}}
    save("comparacion.json", result)
    md = "# INUDI Perú · Cálculo de infraestructura\n\nEstimación a 36 meses en USD constantes. Fecha de consulta: 2026-12-07. No es una cotización ni un gasto efectuado.\n\n"
    md += table(["Concepto", "Físico USD", "Cloud USD"], [
        ["Desembolso inicial", money(upfront_physical), money(setup_cloud)],
        ["Mensual año 1", money(months[0]["fisico_recurrente"]), money(months[0]["cloud_recurrente"])],
        ["Mensual año 2", money(months[12]["fisico_recurrente"]), money(months[12]["cloud_recurrente"])],
        ["Mensual año 3", money(months[24]["fisico_recurrente"]), money(months[24]["cloud_recurrente"])],
        ["Baterías mes 30", money(o["baterias_recambio_usd"]), "0.00"],
        ["Total 36 meses", money(cum_p), money(cum_c)]])
    md += "\n## Inversión física\n\n" + table(["Equipo", "Cantidad", "USD/unidad", "USD total", "Origen"],
        [[x["concepto"], x["cantidad"], money(x["unitario"]), money(x["total"]), x["tipo"] + " (" + x["fuente"] + ")"] for x in capex_rows])
    md += f"\nCAPEX base {money(base)}; contingencia 15 % {money(contingency)}; instalación {money(setup_physical)}.\n\n"
    md += "## Operación física mensual\n\n" + table(["Concepto", "USD/mes"], [[k, money(v)] for k, v in physical_lines.items()])
    md += "\n## Operación cloud mensual, año 1\n\n" + table(["Concepto", "USD/mes"], [[k, money(v)] for k, v in months[0]["lineas_cloud"].items()])
    md += "\n## Sensibilidad un factor a la vez\n\n" + table(["Escenario", "TCO USD"], [[k, money(v)] for k, v in result["sensibilidad"].items()])
    md += "\nLos alcances, exclusiones y referencias están en [comparación técnica y económica](../../docs/COMPARACION_TECNICA_Y_ECONOMICA.md).\n"
    (OUT / "TABLAS.md").write_text(md, encoding="utf-8")
    files = [ROOT / "config/diseno/escenario.json", ROOT / "scripts/calcular_diseno.py", ROOT / "scripts/graficar_diseno.py",
             *sorted((ROOT / "tmp/diseno").glob("azure-*.json"))]
    save("entradas_sha256.json", {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    print(json.dumps({k: result[k] for k in ["tco_fisico", "tco_cloud", "inversion_inicial_fisico", "cruce_meses"]}, default=number))


selected = []
if __name__ == "__main__":
    main()

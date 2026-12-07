"""Analisis distribuido y evidencia de ejecucion; no publica el escenario generado."""

from contextlib import redirect_stdout
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sys
import urllib.request

from pyspark import StorageLevel
from pyspark.sql import SparkSession, functions as F, types as T

run_id = sys.argv[1]
directory = Path("/datos") / run_id
output = directory / "salidas"
output.mkdir()
spark = SparkSession.builder.appName("INUDI-Analisis").config("spark.sql.session.timeZone", "UTC").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
enrollment_schema = T.StructType([T.StructField("id", T.LongType()), T.StructField("alumno_id", T.LongType()),
    T.StructField("curso_id", T.IntegerType()), T.StructField("codigo", T.StringType()), T.StructField("nombre", T.StringType()),
    T.StructField("fecha", T.TimestampType()), T.StructField("estado", T.StringType())])
activity_schema = T.StructType([T.StructField("fecha", T.TimestampType()), T.StructField("ruta", T.StringType()),
    T.StructField("estado_http", T.IntegerType()), T.StructField("latencia_ms", T.DoubleType())])
cached = []


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def analyze(name):
    source = directory / name
    target = output / name; target.mkdir()
    registrations = spark.read.schema(enrollment_schema).option("header", True).option("timestampFormat", "yyyy-MM-dd HH:mm:ss").csv(str(source / "matriculas.csv")).repartition(8).persist(StorageLevel.MEMORY_ONLY)
    requests = spark.read.schema(activity_schema).option("header", True).option("timestampFormat", "yyyy-MM-dd HH:mm:ss").csv(str(source / "actividad.csv")).repartition(8).persist(StorageLevel.MEMORY_ONLY)
    cached.extend([registrations, requests])
    total = registrations.count(); traffic = requests.count()
    assert registrations.filter(F.col("fecha").isNull() | F.col("curso_id").isNull()).count() == 0
    assert requests.filter(F.col("fecha").isNull() | F.col("estado_http").isNull()).count() == 0
    by_course = registrations.groupBy("curso_id", "codigo", "nombre").agg(F.count("*").alias("matriculas")).orderBy("curso_id")
    by_hour = requests.withColumn("hora", F.hour(F.from_utc_timestamp("fecha", "America/Lima"))).groupBy("hora").agg(
        F.count("*").alias("solicitudes"), F.sum(F.when(F.col("estado_http") >= 400, 1).otherwise(0)).alias("errores")).orderBy("hora")
    errors = requests.filter(F.col("estado_http") >= 400).groupBy("estado_http").agg(F.count("*").alias("cantidad")).orderBy("estado_http")
    summary = {"total_matriculas": total, "total_solicitudes": traffic,
        "por_curso": [row.asDict() for row in by_course.collect()], "por_hora": [row.asDict() for row in by_hour.collect()],
        "errores": [row.asDict() for row in errors.collect()]}
    summary["total_errores"] = sum(row["cantidad"] for row in summary["errores"])
    reference = json.loads((source / "esperado.json").read_text(encoding="utf-8"))
    assert summary == reference, (name, summary, reference)
    write_json(target / "resumen.json", summary)
    for label, frame in [("por_curso", by_course), ("por_hora", by_hour), ("errores", errors)]:
        frame.coalesce(1).write.mode("error").json(str(target / label))
    plan = io.StringIO()
    with redirect_stdout(plan): by_course.explain(mode="formatted")
    (target / "plan.txt").write_text(plan.getvalue(), encoding="utf-8")
    (target / "linaje.txt").write_bytes(registrations.rdd.toDebugString())
    print(json.dumps({"fuente": name, "matriculas": total, "solicitudes": traffic, "referencia_igual": True}), flush=True)


try:
    analyze("carga")
    analyze("operacion")
    application_id = spark.sparkContext.applicationId
    rest = "http://127.0.0.1:4040/api/v1/applications/" + application_id
    evidence = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "application_id": application_id,
        "master": spark.sparkContext.master, "spark_version": spark.version, "particiones": 8}
    for key, path in [("ejecutores", "/executors"), ("etapas", "/stages"), ("trabajos", "/jobs"), ("cache", "/storage/rdd")]:
        with urllib.request.urlopen(rest + path, timeout=15) as response: evidence[key] = json.load(response)
    active = [executor for executor in evidence["ejecutores"] if executor["id"] != "driver" and executor["totalTasks"] > 0]
    assert len(active) == 2 and len({executor["hostPort"].rsplit(":", 1)[0] for executor in active}) == 2, active
    assert any(rdd["numCachedPartitions"] == 8 and rdd["memoryUsed"] > 0 for rdd in evidence["cache"]), evidence["cache"]
    evidence["aprobado"] = True
    write_json(output / "ejecucion.json", evidence)
finally:
    spark.stop()

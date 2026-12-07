"""Reprocesa fuentes conservadas sobre el disco acotado, sin publicar otro reporte."""
from datetime import datetime, timezone
import json
import shutil
import sys
from time import monotonic, sleep

sys.dont_write_bytecode=True
import cuotas_local as q
import kubernetes_local as k


def main():
    source=k.ROOT/"datos/analitica/20261207T162536931468Z"
    identifier=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target=k.ROOT/"datos/analitica"/identifier
    target.mkdir()
    for name in ("carga","operacion"): shutil.copytree(source/name,target/name)
    (target/"eventos").mkdir()
    env=target/"spark.env"
    env.write_text((k.ROOT/"config/spark.env").read_text(encoding='utf-8')+"\nSPARK_RUN="+identifier+"\n",encoding="utf-8")
    compose=["docker","compose","--env-file",env,"-f",k.ROOT/"infraestructura/spark/compose.yaml"]
    original=k.snapshot(); kube=k.node_running()
    result={"aprobado":False,"ejecucion":identifier,"fuente_conservada":source.relative_to(k.ROOT).as_posix(),"publicacion_reporte":False}
    started=False
    try:
        if kube: k.stop()
        q.preparar(); q.stage_run(identifier)
        started=True
        k.run([*compose,"up","-d","master","worker-1","worker-2"])
        deadline=monotonic()+90
        while True:
            probe=k.run([*compose,"exec","-T","master","python3","-c","import urllib.request,json; print(json.dumps(json.load(urllib.request.urlopen('http://master:8080/json/'))))"],check=False)
            if probe.returncode==0 and len([w for w in json.loads(probe.stdout)["workers"] if w["state"]=="ALIVE"])==2: break
            if monotonic()>deadline: raise RuntimeError("No iniciaron ambos Workers")
            sleep(2)
        k.run([*compose,"up","-d","driver"])
        driver=k.run([*compose,"ps","--all","--quiet","driver"]).stdout.decode().strip()
        deadline=monotonic()+600; samples=[]
        print("Spark procesa las dos fuentes sobre el disco de 1 GiB.",flush=True)
        while True:
            state=json.loads(k.run(["docker","inspect",driver]).stdout)[0]["State"]
            samples.append(k.run(["docker","stats","--no-stream","--format","{{json .}}"],timeout=20).stdout.decode())
            if state["Status"]=="exited": break
            if monotonic()>deadline: raise RuntimeError("Spark excedio diez minutos")
            sleep(3)
        k.write_json(target/"recursos.json",samples)
        assert state["ExitCode"]==0,state
        q.export_run(identifier)
        execution=json.loads((target/"salidas/ejecucion.json").read_text(encoding='utf-8'))
        assert execution["aprobado"]
        for name in ("carga","operacion"):
            assert json.loads((target/"salidas"/name/"resumen.json").read_text(encoding='utf-8'))==json.loads((source/"salidas"/name/"resumen.json").read_text(encoding='utf-8'))
        result["red"]=q.estado_red()
        assert not any(e["contenedor"].startswith("inudi-analitica-") for e in result["red"]["errores"])
        for name in ("master","worker-1","worker-2","driver"):
            assert "inudi-analitica-"+name+"-1" in result["red"]["contenedores"]
        result.update(aprobado=True,resultados_iguales=True,ejecutores_con_tareas=[e["totalTasks"] for e in execution["ejecutores"] if e["id"]!="driver"])
    finally:
        if started:
            (target/"contenedores.log").write_bytes(k.run([*compose,"logs","--no-color"],check=False).stdout)
            k.run([*compose,"stop"],check=False)
            q.export_run(identifier)
        if kube: k.start()
        result["datos_secuencias_sin_cambios"]=original==k.snapshot()
        result["aprobado"]=result["aprobado"] and result["datos_secuencias_sin_cambios"]
        k.write_json(q.EVIDENCE/"spark-con-cuotas.json",result)
        k.write_json(q.EVIDENCE/("spark-"+identifier+".json"),result)
        print(json.dumps(result,ensure_ascii=False))


if __name__=="__main__": main()

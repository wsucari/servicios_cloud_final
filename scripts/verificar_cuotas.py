"""Verificación real de discos y transferencia acotada; no modifica matrículas."""
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep

sys.dont_write_bytecode = True
import cuotas_local as q
import kubernetes_local as k

OUT = q.EVIDENCE
SIZE = 8*1024**2
NAMESPACE = "inudi-pruebas-cuotas"
SERVER = '''import socket
s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('0.0.0.0',9001)); s.listen(1); s.settimeout(120)
print('READY',flush=True)
c,_=s.accept(); c.settimeout(100); left=8388608
while left:
 b=c.recv(min(65536,left)); assert b and not any(b); left-=len(b)
c.sendall(b'K'); block=bytes(65536)
for _ in range(128): c.sendall(block)
c.close(); s.close(); print('COMPLETE',flush=True)
'''
CLIENT = '''import json,socket,time,sys
n=8388608; block=bytes(65536); s=socket.create_connection((sys.argv[1],9001),timeout=60); s.settimeout(60)
t=time.monotonic()
for _ in range(128): s.sendall(block)
assert s.recv(1)==b'K'; ingreso=time.monotonic()-t
t=time.monotonic(); left=n
while left:
 b=s.recv(min(65536,left)); assert b and not any(b); left-=len(b)
salida=time.monotonic()-t; s.close()
print(json.dumps({'bytes_por_sentido':n,'ingreso_segundos':ingreso,'egreso_segundos':salida,'ingreso_bps':n*8/ingreso,'egreso_bps':n*8/salida,'contenido_validado':True}),flush=True)
'''


def main():
    original = k.snapshot()
    report = {"aprobado":False,"protocolo":{"bytes_por_sentido":SIZE,"cuota_bps":5000000,
        "rango_aceptacion_bps":[2500000,6000000],"criterio":"ambos sentidos entre 0.5 y 1.2 de la cuota; 8 MiB de ceros validados, una conexión, sin escrituras de negocio"}}
    k.write_json(OUT/"protocolo-red.json",report["protocolo"])
    disk_code = "import json,os; p='/destino'; s=os.statvfs(p); d=json.load(open(p+'/.inudi-cuota.json')); d.update(capacidad_util_bytes=s.f_blocks*s.f_frsize,libre_bytes=s.f_bavail*s.f_frsize,dispositivo=[os.major(os.stat(p).st_dev),os.minor(os.stat(p).st_dev)]); print(json.dumps(d))"
    disks = {}
    for role,value in q.CONFIG["roles"].items():
        result=q.helper(["-c",disk_code],[(value["volumen"],"/destino",True)],entrypoint="python")
        d=json.loads(result.stdout); assert d["dispositivo"]==[7,value["loop"]]
        assert d["capacidad_util_bytes"]<=value["mib"]*1024**2
        disks[role]=d
    report["discos"]=disks
    pods=[p for p in k.get("pods")["items"] if p["metadata"].get("labels",{}).get("app")=="matriculas" and p["status"].get("phase")=="Running"]
    assert len(pods)==2
    pod=pods[0]; name=pod["metadata"]["name"]; ip=pod["status"]["podIP"]
    report["pods"]=[{"nombre":p["metadata"]["name"],"recursos":p["spec"]["containers"][0]["resources"],
        "inicios":p["status"]["initContainerStatuses"]} for p in pods]
    report["resourcequota"]=k.get("resourcequota/presupuesto-local")
    for p in pods:
        assert all(i.get("state",{}).get("terminated",{}).get("exitCode")==0 for i in p["status"]["initContainerStatuses"])
        (OUT/(p["metadata"]["name"]+"-red.txt")).write_bytes(k.kubectl("logs",p["metadata"]["name"],"-n","inudi","-c","limitar-red").stdout)
    manifest={"apiVersion":"v1","kind":"List","items":[
        {"apiVersion":"v1","kind":"Namespace","metadata":{"name":NAMESPACE}},
        {"apiVersion":"networking.k8s.io/v1","kind":"NetworkPolicy","metadata":{"name":"prueba-cuota-tcp","namespace":"inudi"},
         "spec":{"podSelector":{"matchLabels":{"app":"matriculas"}},"policyTypes":["Ingress"],"ingress":[{"from":[{"namespaceSelector":{"matchLabels":{"kubernetes.io/metadata.name":NAMESPACE}},"podSelector":{"matchLabels":{"app":"prueba-cuota"}}}],"ports":[{"protocol":"TCP","port":9001}]}]}}]}
    probe_name="red-"+q.RUN.lower()
    probe={"apiVersion":"v1","kind":"Pod","metadata":{"name":probe_name,"namespace":NAMESPACE,"labels":{"app":"prueba-cuota"}},
        "spec":{"restartPolicy":"Never","automountServiceAccountToken":False,
        "securityContext":{"runAsNonRoot":True,"runAsUser":1000,"seccompProfile":{"type":"RuntimeDefault"}},
        "containers":[{"name":"cliente","image":k.CONFIG["api_image"],"imagePullPolicy":"Never","command":["python","-B","-c",CLIENT,ip],
            "resources":{"requests":{"cpu":"20m","memory":"16Mi"},"limits":{"cpu":"100m","memory":"64Mi"}},
            "securityContext":{"readOnlyRootFilesystem":True,"allowPrivilegeEscalation":False,"capabilities":{"drop":["ALL"]}}}]}}
    k.write_json(OUT/"manifiesto-prueba-red.json",{"politica":manifest,"cliente":probe,"servidor_python":SERVER})
    server=None
    try:
        k.kubectl("apply","-f","-",data=json.dumps(manifest).encode())
        server=subprocess.Popen(["docker","exec","-i",k.NODE,"kubectl","exec","-n","inudi",name,"-c","api","--","python","-B","-c",SERVER],cwd=q.ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        assert server.stdout.readline().strip()==b"READY"
        print("Transferencia de 8 MiB por sentido en curso.",flush=True)
        k.kubectl("apply","-f","-",data=json.dumps(probe).encode())
        deadline=monotonic()+120
        while True:
            current=k.get("pod/"+probe_name,namespace=NAMESPACE)
            phase=current["status"].get("phase")
            if phase in ("Succeeded","Failed"): break
            if monotonic()>deadline: raise RuntimeError("La transferencia excedio su plazo")
            sleep(2)
        raw=k.kubectl("logs",probe_name,"-n",NAMESPACE).stdout
        (OUT/(probe_name+".log")).write_bytes(raw)
        assert phase=="Succeeded",raw
        measurements=json.loads(raw)
        assert all(2500000<=measurements[key]<=6000000 for key in ("ingreso_bps","egreso_bps")),measurements
        stdout,stderr=server.communicate(timeout=10)
        assert server.returncode==0 and b"COMPLETE" in stdout,(stdout,stderr)
        report["transferencia"]=measurements
        cid=pod["status"]["containerStatuses"][0]["containerID"].split("://")[1]
        inspect=json.loads(k.run(["docker","exec",k.NODE,"crictl","inspect",cid]).stdout)
        pid=inspect["info"]["pid"]
        tc={}
        for device in ("eth0","ifbapi"):
            value=q.helper(["-t",str(pid),"-n","--","tc","-j","-s","qdisc","show","dev",device],privileged=True,pid="container:"+k.NODE,entrypoint="nsenter")
            tc[device]=json.loads(value.stdout)
            assert any(item["kind"]=="tbf" for item in tc[device])
        report["tc_despues_transferencia"]=tc
        report["red_compose"]=q.estado_red()
        assert not report["red_compose"].get("errores_activos",{})
        report["datos_secuencias_sin_cambios"]=(original==k.snapshot())
        assert report["datos_secuencias_sin_cambios"]
        report["aprobado"]=True
    finally:
        k.kubectl("delete","networkpolicy","prueba-cuota-tcp","-n","inudi","--ignore-not-found",check=False)
        if server and server.poll() is None:
            # El socket remoto tiene timeout; no borrar ni reiniciar el pod de negocio.
            server.communicate(timeout=125)
        k.write_json(OUT/"verificacion.json",report)
        print(json.dumps(report,ensure_ascii=False))


if __name__=="__main__": main()

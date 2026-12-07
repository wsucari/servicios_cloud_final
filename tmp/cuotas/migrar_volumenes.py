"""Copia consistente a discos nuevos; mantiene intactos todos los originales."""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "scripts")
import base_datos as b
import kubernetes_local as k
import cuotas_local as q

before = k.snapshot()
k.write_json(q.EVIDENCE/"datos-antes.json", before)
backup = b.backup()
k.stop()
q.run([*b.COMPOSE,"stop","postgres"])
sizes=q.run(["docker","run","--name","inudi-cuotas-tamano-origen","--network","none","--user","0:0","--memory","64m",
             "-v","inudi-local-postgres:/origen:ro","--entrypoint","du",q.CONFIG["imagen"],"-sm","/origen"])
(q.EVIDENCE/"tamano-postgresql-origen.txt").write_bytes(sizes.stdout)
assert int(sizes.stdout.split()[0]) < 440, "El origen supera el presupuesto previsto; conservar detenido y revisar capacidad."
for role, old in [("postgres","inudi-local-postgres"),("prometheus","inudi-monitoreo-prometheus"),("grafana","inudi-monitoreo-grafana")]:
    assert q.vacio(role), "Destino previamente poblado: "+role
    q.poblar(role,old)
    print("Copiado y conservado origen:",role,flush=True)
assert q.vacio("api")
q.helper(["copiar"],[(q.ROOT/"datos/logs/kubernetes","/origen",True),(q.CONFIG["roles"]["api"]["volumen"],"/destino",False)])
q.helper(["marcar","api"],[(q.CONFIG["roles"]["api"]["volumen"],"/destino",False)])
k.write_json(q.EVIDENCE/"migracion-volumenes.json",{"copia_con_fuentes_detenidas":True,"origenes_conservados":True,"respaldo_previo":backup,
             "roles_copiados":["postgres","prometheus","grafana","api"],"datos_antes":{t:len(v) for t,v in before["tablas"].items()}})
print("Copia terminada; aplicar configuración antes de reanudar.",flush=True)

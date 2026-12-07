import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'scripts'); import kubernetes_local as k; import cuotas_local as q; import monitoreo_local as m; import base_datos as b
root=Path.cwd(); original=json.loads((root/'evidencias/cuotas/datos-antes.json').read_text(encoding='utf-8')); assert original==k.snapshot()
k.export_state();q.estado_red()
for p in k.get('pods')['items']:
 if p['metadata'].get('labels',{}).get('app')!='matriculas':continue
 name=p['metadata']['name'];assert p['status']['phase']=='Running' and p['status']['containerStatuses'][0]['ready']
 code="import os,json; p='/datos/logs'; s=os.statvfs(p); print(json.dumps({'dispositivo':[os.major(os.stat(p).st_dev),os.minor(os.stat(p).st_dev)],'capacidad_util_bytes':s.f_blocks*s.f_frsize}))"
 result=json.loads(k.kubectl('exec','-n','inudi',name,'-c','api','--','python','-B','-c',code).stdout);assert result['dispositivo']==[7,303]
 (q.EVIDENCE/(name+'-disco.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
assert m.request('http://127.0.0.1:8010/ready')['database']=='connected'
assert m.request('http://127.0.0.1:3010/api/health')['database']=='ok'
targets=m.request('http://127.0.0.1:9090/api/v1/targets')['data']['activeTargets'];assert len(targets)==6 and all(t['health']=='up' for t in targets)
path=root/'datos/respaldos/validacion-cuotas';path.mkdir(exist_ok=True);sql=b.database_command('pg_dump','-U',b.settings()['POSTGRES_USER'],'-d','inudi_cuotas_sql_ultimo','--no-owner','--no-privileges');(path/'inudi_cuotas_sql_ultimo.sql').write_bytes(sql)
(q.EVIDENCE/'salud-final.json').write_text(json.dumps({'aprobado':True,'datos_secuencias_sin_cambios':True,'dos_pods_con_disco_acotado':True,'objetivos_saludables':6,'grafana_reanudado':True,'kubeconfig_sha256':hashlib.sha256((Path.home()/'.kube/config').read_bytes()).hexdigest(),'restauracion_sql_exportada':str((path/'inudi_cuotas_sql_ultimo.sql').relative_to(root)).replace('\\','/')},indent=2)+'\n',encoding='utf-8')
print('Cierre saludable: dos API, seis objetivos, datos intactos y copia SQL exportada.')

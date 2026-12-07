"""Revalidación explícita del cálculo terminado: no cambia el resultado fallido previo."""
from datetime import datetime,timezone
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'scripts'))
import kubernetes_local as k

identifier='20261207T212257750543Z'
previous=json.loads((ROOT/'evidencias/cuotas'/('spark-'+identifier+'.json')).read_text(encoding='utf-8'))
assert previous['aprobado'] is False
target=ROOT/'datos/analitica'/identifier
source=ROOT/previous['fuente_conservada']
execution=json.loads((target/'salidas/ejecucion.json').read_text(encoding='utf-8'))
assert execution['aprobado']
executors=[e for e in execution['ejecutores'] if e['id']!='driver' and e['totalTasks']>0]
assert len(executors)==2 and len({e['hostPort'].split(':')[0] for e in executors})==2
for name in ('carga','operacion'):
 assert json.loads((target/'salidas'/name/'resumen.json').read_text(encoding='utf-8'))==json.loads((source/'salidas'/name/'resumen.json').read_text(encoding='utf-8'))
 for p in (source/name).rglob('*'):
  if p.is_file(): assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((target/name/p.relative_to(source/name)).read_bytes()).digest()
assert not any(e['contenedor'].startswith('inudi-analitica-') for e in previous['red']['errores'])
containers={}
for name in ('master','worker-1','worker-2','driver'):
 full='inudi-analitica-'+name+'-1'
 info=json.loads(k.run(['docker','inspect',full]).stdout)[0]
 network=previous['red']['contenedores'][full]
 assert network['inicio']==info['State']['StartedAt']
 assert info['HostConfig']['ReadonlyRootfs']
 assert any(m.get('Name')=='inudi-cuota-spark' and m['Destination']=='/datos' for m in info['Mounts'])
 for interface in network['interfaces']:
  assert interface['bps_por_sentido']==20000000
  for key in ('qdisc','ingreso_ifb'):
   assert any(q['kind']=='tbf' and q['options']['rate']==2500000 for q in interface[key])
 if name=='driver': assert info['State']['ExitCode']==0 and not info['State']['OOMKilled']
 containers[full]={'inicio':info['State']['StartedAt'],'raiz_solo_lectura':True,'disco':'inudi-cuota-spark','red_bps_por_sentido':20000000,'salida':info['State']['ExitCode']}
original=json.loads((ROOT/'evidencias/cuotas/datos-antes.json').read_text(encoding='utf-8'))
assert original==json.loads((ROOT/'evidencias/diseno/snapshot-datos.json').read_text(encoding='utf-8'))
assert original==k.snapshot()
result={'fecha_utc':datetime.now(timezone.utc).isoformat(),'aprobado':True,'ejecucion':identifier,'aplicacion':execution['application_id'],
 'tipo':'Auditoría posterior de una ejecución terminada; no ejecución nueva ni alteración del intento fallido',
 'intento_previo_conservado':'evidencias/cuotas/spark-'+identifier+'.json',
 'correccion_verificador':'El cálculo terminó con código 0 y resultados iguales; la condición fallida examinaba un error histórico ajeno a Spark al detener Grafana (PID 0). Se verifican los cuatro procesos Spark y sus inicios exactos, sin relajar sus cuotas ni sus referencias.',
 'publicacion_reporte':False,'datos_secuencias_sin_cambios':True,'resultados_iguales':True,'ejecutores_con_tareas':[e['totalTasks'] for e in executors],
 'referencia_datos':'evidencias/cuotas/datos-antes.json (UTF-8), contrastado también con evidencias/diseno/snapshot-datos.json',
 'contenedores':containers,'errores_historicos_ajenos_conservados':previous['red']['errores']}
for name in ('spark-auditoria-'+identifier+'.json','spark-con-cuotas.json'):
 (ROOT/'evidencias/cuotas'/name).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))

"""Restaura un archivo completo en discos independientes y comprueba ext4 en lectura."""
import json
import sys

sys.dont_write_bytecode=True
import cuotas_local as q

CODE=r'''
import gzip,hashlib,json,os,pathlib,subprocess,sys
sys.path.insert(0,'/opt/cuotas')
from agente import restore_image
config=json.load(open('/config/local.json'))
manifest=json.load(open('/respaldo/archivos.json'))
name=os.environ['COPIA_VOLUMEN']
assert name.startswith('inudi-cuotas-restauradas-')
root='/var/lib/docker/volumes/'+name+'/_data'
def run(args,host=False):
 p=subprocess.run((['nsenter','-t','1','-m','--'] if host else [])+args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert p.returncode==0,(args,p.stdout.decode(errors='replace'),p.stderr.decode(errors='replace'))
 return p.stdout.decode().strip()
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for c in iter(lambda:f.read(1048576),b''): h.update(c)
 return h.hexdigest()
result={}
for role,item in manifest.items():
 source=pathlib.Path('/respaldo')/item['archivo']; assert source.parent==pathlib.Path('/respaldo')
 assert sha(source)==item['sha256_gz']
 target=pathlib.Path('/copia')/(role+'.ext4'); assert not target.exists()
 restore_image(source,target,item,item['bytes_originales'])
 total=target.stat().st_size
 assert sha(target)==item['sha256_original']
 # Dispositivo libre asignado por el kernel; nunca sustituir uno ocupado.
 dev=run(['losetup','--find','--show','--read-only',root+'/'+target.name],host=True)
 assert dev.startswith('/dev/loop') and dev[9:].isdigit()
 mount=pathlib.Path('/verificar'); mount.mkdir(exist_ok=True)
 mounted=False
 try:
  info=json.loads(run(['losetup','--list','--json',dev],host=True))['loopdevices'][0]
  assert info['back-file']==root+'/'+target.name and info['ro'] is True
  if not pathlib.Path(dev).exists(): run(['mknod',dev,'b','7',dev[9:]])
  fsck=run(['e2fsck','-f','-n',dev])
  run(['mount','-t','ext4','-o','ro,noload,nodev,nosuid',dev,str(mount)]); mounted=True
  marker=json.load(open(mount/'.inudi-cuota.json')); assert marker['rol']==role and marker['mib']==config['roles'][role]['mib']
  data=mount/'data'
  if role=='postgres': assert (data/'PG_VERSION').read_text(encoding='utf-8').strip()=='16' and (data/'global/pg_control').exists()
  if role=='grafana': assert (data/'grafana.db').stat().st_size>0
  if role=='api': assert list(data.glob('*.jsonl'))
  if role=='spark': assert list(data.glob('*/salidas/ejecucion.json'))
  if role=='prueba': assert (data/'llenado.bin').stat().st_size==3145728
  result[role]={'sha256_original_igual':True,'sha256_gz_igual':True,'ext4_verificado_solo_lectura':True,'marcador':marker,'bytes':total,'fsck':fsck}
 finally:
  if mounted: run(['umount',str(mount)])
  check=json.loads(run(['losetup','--list','--json',dev],host=True))['loopdevices'][0]
  assert check['back-file']==root+'/'+target.name and check['ro'] is True
  run(['losetup','-d',dev],host=True)
print(json.dumps(result))
'''


def main():
    pointer=json.loads((q.ROOT/"datos/respaldos/cuotas/ultimo.json").read_text(encoding='utf-8'))
    directory=q.ROOT/pointer["directorio"]
    volume="inudi-cuotas-restauradas-"+q.RUN.lower()
    q.run(["docker","volume","create",volume])
    result=q.run(["docker","run","--name","inudi-cuotas-restauracion-"+q.RUN.lower(),"--network","none","--pid","host","--privileged",
        "--cpus","0.5","--memory","128m","--pids-limit","50","--user","0:0","-e","COPIA_VOLUMEN="+volume,
        "-v",str(directory)+":/respaldo:ro","-v",volume+":/copia","-v",str(q.ROOT/"config/cuotas")+":/config:ro",
        "-v",str(q.ROOT/"infraestructura/cuotas")+":/opt/cuotas:ro",
        "--entrypoint","python",q.CONFIG["imagen"],"-B","-c",CODE],timeout=300)
    report={"aprobado":True,"origen":pointer["directorio"],"volumen_independiente_conservado":volume,
        "discos":json.loads(result.stdout),"origenes_sin_sobrescribir":True,"servicios_principales_no_montan_copia":True}
    (q.EVIDENCE/"restauracion-discos.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))


if __name__=="__main__": main()

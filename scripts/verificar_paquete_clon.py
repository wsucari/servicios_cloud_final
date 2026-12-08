"""Restaurar SQL/API y monitoreo en destinos nuevos desde los archivos de un clon."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import urllib.request

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import base_datos as database
import monitoreo_local as monitoring


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--referencia', default='evidencias/portabilidad/negocio-origen.json')
    parser.add_argument('--puerto', type=int, default=8012)
    args = parser.parse_args()
    reference = json.loads((ROOT/args.referencia).read_text(encoding='utf-8'))
    source = ROOT/reference['respaldo']['archivo']
    content = source.read_bytes()
    assert hashlib.sha256(content).hexdigest() == reference['respaldo']['sha256']
    assert 1024 <= args.puerto <= 65535 and args.puerto not in (8010, 3010, 9090)
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', args.puerto))
    identifier = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ').lower()
    project = 'inudi-validacion-clon-'+identifier
    directory = ROOT/'datos/recuperacion'/project
    directory.mkdir(parents=True, exist_ok=False)
    (directory/'logs').mkdir()
    config = database.settings()
    values = {**config, 'RECUPERACION_PUERTO':str(args.puerto), 'RECUPERACION_VOLUMEN':project+'-postgres',
              'RECUPERACION_LOGS':os.path.relpath(directory/'logs', ROOT/'infraestructura/recuperacion').replace('\\','/')}
    env = directory/'recuperacion.env'
    env.write_text('\n'.join(key+'='+value for key,value in values.items())+'\n',encoding='utf-8')
    override = directory/'cuotas.yaml'
    override.write_text('services:\n  postgres:\n    mem_limit: 192m\n    cpus: 0.5\n  api:\n    mem_limit: 192m\n    cpus: 0.25\n', encoding='utf-8')
    compose = ['docker','compose','--env-file',str(env),'-p',project,'-f',str(ROOT/'infraestructura/recuperacion/compose.yaml'),'-f',str(override)]
    evidence = ROOT/'evidencias/portabilidad'/project
    evidence.mkdir(parents=True, exist_ok=False)
    proof = {'aprobado':False,'proyecto_independiente':project,'puerto':args.puerto,
             'respaldo_origen':reference['respaldo'],'limite':'Clon en otra carpeta de esta PC y mismo motor Docker; no reinstalación de Windows/Docker ni prueba de otra arquitectura.'}

    def save():
        (evidence/'resultado.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

    def run(arguments, data=None, check=True):
        result = subprocess.run([str(x) for x in arguments],cwd=ROOT,input=data,capture_output=True,timeout=240)
        with (evidence/'comandos.jsonl').open('a',encoding='utf-8') as trace:
            trace.write(json.dumps({'comando':[str(x) for x in arguments],'codigo':result.returncode,
                'stdout':result.stdout.decode('utf-8',errors='replace'),'stderr':result.stderr.decode('utf-8',errors='replace')},ensure_ascii=False)+'\n')
        if check and result.returncode:
            raise RuntimeError(result.stderr.decode('utf-8',errors='replace')[-2000:])
        return result

    def sql(query):
        result=run([*compose,'exec','-T','postgres','psql','-X','-At','-v','ON_ERROR_STOP=1','-U',config['POSTGRES_USER'],'-d',config['POSTGRES_DB'],'-c',query])
        return result.stdout.decode('utf-8').strip()

    save()
    try:
        run([*compose,'up','-d','--wait','postgres'])
        run([*compose,'exec','-T','postgres','psql','-X','-v','ON_ERROR_STOP=1','--single-transaction','-U',config['POSTGRES_USER'],'-d',config['POSTGRES_DB']],data=content)
        tables={}
        for name in ('cursos','alumnos','matriculas','esquema_migraciones','analisis_ejecuciones'):
            order='archivo' if name=='esquema_migraciones' else 'id'
            tables[name]=json.loads(sql(f"SELECT COALESCE(json_agg(t ORDER BY {order}), '[]'::json)::text FROM {name} t"))
        state={'tablas':tables,'secuencias':{name:sql('SELECT last_value, is_called FROM '+name) for name in ('cursos_id_seq','alumnos_id_seq','matriculas_id_seq','analisis_ejecuciones_id_seq')}}
        assert state == reference['estado'], 'Datos o secuencias diferentes del corte de referencia.'
        proof['tablas_y_secuencias_iguales']=True
        proof['filas']={name:len(rows) for name,rows in tables.items()}
        (evidence/'estado-restaurado.json').write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        assert sql('SELECT count(*) FROM alumnos WHERE email <> lower(btrim(email))')=='0'
        assert sql('SELECT count(*) FROM (SELECT alumno_id,curso_id FROM matriculas GROUP BY alumno_id,curso_id HAVING count(*)>1) t')=='0'
        run([*compose,'up','-d','--no-build','--wait','api'])
        http=[]
        for route in ('/','/ready','/api/v1/cursos','/api/v1/alumnos?limite=100','/api/v1/matriculas?limite=100','/api/v1/reportes','/assets/app.js','/assets/styles.css'):
            with urllib.request.urlopen(f'http://127.0.0.1:{args.puerto}'+route,timeout=15) as response:
                body=response.read(); assert response.status==200
            if route.startswith('/assets/'):
                assert body == (ROOT/'sistema/api/app/static'/route.rsplit('/',1)[1]).read_bytes(), route
            http.append({'ruta':route,'codigo':200,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()})
        proof['http']=http
        proof['archivos_api_iguales_al_clon']=True
        exported=run([*compose,'exec','-T','postgres','pg_dump','-U',config['POSTGRES_USER'],'-d',config['POSTGRES_DB'],'--no-owner','--no-privileges','--clean','--if-exists']).stdout
        (directory/'recuperada.sql').write_bytes(exported)
        proof['sql_copia_exportado']=(directory/'recuperada.sql').relative_to(ROOT).as_posix()
        pg=run([*compose,'ps','--quiet','postgres']).stdout.decode().strip()
        api=run([*compose,'ps','--quiet','api']).stdout.decode().strip()
        proof['recursos']=[json.loads(line) for line in run(['docker','stats','--no-stream','--format','{{json .}}',pg,api]).stdout.decode().splitlines() if line.strip()]
        pointer=json.loads((ROOT/'datos/respaldos/monitoreo/ultimo.json').read_text(encoding='utf-8'))
        restored=monitoring.restore_files(ROOT/pointer['directorio'],project+'-prometheus',project+'-grafana')
        proof['monitoreo_restaurado']=json.loads(restored.stdout)
        proof['archivo_monitoreo']=pointer['directorio']
        proof['aprobado']=True
    except BaseException as error:
        proof['error']=str(error)
        raise
    finally:
        run([*compose,'logs','--no-color'],check=False)
        run([*compose,'stop'],check=False)
        save()
    print(json.dumps(proof,ensure_ascii=False))


if __name__=='__main__':
    main()

"""Descargar imágenes públicas fijadas y construir las propias desde el código."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'datos/imagenes-docker/manifest.json'


def command(*args, check=True):
    result = subprocess.run(['docker', *map(str, args)], cwd=ROOT, capture_output=True)
    if check and result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', errors='replace')[-2000:])
    return result


def environment(path):
    return dict(line.strip().split('=', 1) for line in (ROOT/path).read_text(encoding='utf-8').splitlines()
                if line.strip() and not line.lstrip().startswith('#'))


def references():
    kubernetes = json.loads((ROOT/'config/kubernetes/local.json').read_text(encoding='utf-8'))
    quotas = json.loads((ROOT/'config/cuotas/local.json').read_text(encoding='utf-8'))
    monitoring = environment('config/monitoreo/local.env')
    spark = environment('config/spark.env')
    import re
    pg = re.search(r'image: (postgres:[^\s]+)', (ROOT/'infraestructura/local/compose.yaml').read_text()).group(1)
    version = kubernetes['k3d_version'].removeprefix('v')
    return {'api': kubernetes['api_image'], 'cuotas': quotas['imagen'], 'postgres': pg,
            'k3s': kubernetes['k3s_image'], 'k3d-tools': 'ghcr.io/k3d-io/k3d-tools:'+version,
            'k3d-proxy': 'ghcr.io/k3d-io/k3d-proxy:'+version,
            'prometheus': monitoring['PROMETHEUS_IMAGE'], 'grafana': monitoring['GRAFANA_IMAGE'],
            'blackbox': monitoring['BLACKBOX_IMAGE'], 'spark': spark['SPARK_IMAGE']}


def inspect(reference):
    result = command('image', 'inspect', reference, check=False)
    return json.loads(result.stdout)[0] if result.returncode == 0 else None


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda: stream.read(1024*1024), b''):
            value.update(data)
    return value.hexdigest()


def verify_manifest():
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    if manifest.get('formato') != 2 or manifest.get('plataforma') != 'linux/amd64':
        raise RuntimeError('Se requiere el manifiesto de imágenes descargables Linux/amd64.')
    refs = references()
    if set(manifest['imagenes']) != set(refs):
        raise RuntimeError('Faltan referencias Docker en el manifiesto.')
    for role, item in manifest['imagenes'].items():
        if item['origen'] != refs[role]:
            raise RuntimeError('Referencia desactualizada: '+role)
        if role in ('api', 'cuotas'):
            context = ROOT/item['contexto']
            if item['metodo'] != 'construir' or not context.is_relative_to(ROOT) or not (context/'Dockerfile').is_file():
                raise RuntimeError('Falta el contexto de construcción: '+role)
        else:
            source = item['origen'].split('@', 1)[0]
            repository = source.rsplit(':', 1)[0]
            if item['metodo'] != 'descargar' or not item['descarga'].startswith(repository):
                raise RuntimeError('El repositorio público no corresponde: '+role)
            digest = item['descarga'].split('@sha256:', 1)
            if len(digest) != 2 or len(digest[1]) != 64 or any(c not in '0123456789abcdef' for c in digest[1]):
                raise RuntimeError('Falta una referencia pública inmutable: '+role)
    return manifest


def prepare(rebuild=False, repull=False):
    manifest = verify_manifest()
    proof = {'aprobado': False, 'fecha_utc': datetime.now(timezone.utc).isoformat(), 'imagenes': {}}
    evidence = ROOT/'evidencias/portabilidad'
    evidence.mkdir(parents=True, exist_ok=True)
    report = evidence/('imagenes-preparadas-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
    try:
        # Primero las públicas; las fuentes API/cuotas se construyen después en ese orden.
        for role, item in manifest['imagenes'].items():
            if item['metodo'] != 'descargar':
                continue
            current = inspect(item['origen'])
            if repull or current is None:
                print(role+': descargando '+item['descarga'], flush=True)
                command('pull', '--platform', 'linux/amd64', item['descarga'])
                if '@sha256:' not in item['origen']:
                    command('tag', item['descarga'], item['origen'])
                current = inspect(item['origen'])
            expected = item['descarga'].rsplit('@', 1)[1]
            if current is None or not any(ref.rsplit('@', 1)[-1] == expected for ref in current.get('RepoDigests', [])):
                raise RuntimeError('La imagen pública no coincide con el digest fijado: '+role)
            if current['Os'] != 'linux' or current['Architecture'] != 'amd64':
                raise RuntimeError('Plataforma incorrecta: '+role)
            proof['imagenes'][role] = {'metodo':'descargar', 'referencia':item['descarga'], 'id':current['Id']}
            print(role+': referencia e ID comprobados', flush=True)
        for role in ('api', 'cuotas'):
            item = manifest['imagenes'][role]
            args = ['build', '--platform', 'linux/amd64', '-t', item['origen']]
            if rebuild:
                args.append('--no-cache')
            args.append(str(ROOT/item['contexto']))
            print(role+': construyendo desde las fuentes del clon', flush=True)
            command(*args)
            current = inspect(item['origen'])
            if current is None or current['Os'] != 'linux' or current['Architecture'] != 'amd64':
                raise RuntimeError('No se construyó una imagen Linux/amd64: '+role)
            proof['imagenes'][role] = {'metodo':'construir', 'contexto':item['contexto'], 'id':current['Id']}
        proof['aprobado'] = True
        return proof
    except Exception as error:
        proof['error'] = str(error)
        raise
    finally:
        report.write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('accion', choices=['preparar', 'verificar'])
    parser.add_argument('--reconstruir', action='store_true', help='Construir API/cuotas sin usar caché de capas')
    parser.add_argument('--descargar', action='store_true', help='Consultar de nuevo los ocho manifiestos públicos fijados')
    args = parser.parse_args()
    result = prepare(rebuild=args.reconstruir, repull=args.descargar) if args.accion == 'preparar' else verify_manifest()
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()

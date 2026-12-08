"""Verificar datos del clon, descargar/construir imágenes y arrancar el sistema."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import imagenes_docker as images


def verify():
    if sys.version_info < (3, 11):
        raise RuntimeError('Instala Python 3.11 o posterior, de 64 bits.')
    checked = []

    def check(relative, expected):
        path = (ROOT/relative).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise RuntimeError('Falta un archivo del clon: '+relative)
        if images.sha(path) != expected:
            raise RuntimeError('Archivo incompleto o alterado: '+relative)
        checked.append(relative)

    manifest = images.verify_manifest()
    sql = json.loads((ROOT/'datos/respaldos/ultimo.json').read_text(encoding='utf-8'))
    check(sql['archivo'], sql['sha256'])
    disks = json.loads((ROOT/'datos/respaldos/cuotas/ultimo.json').read_text(encoding='utf-8'))
    if not disks['consistente_servicios_detenidos_y_discos_desmontados']:
        raise RuntimeError('El respaldo de discos no declara consistencia.')
    for item in disks['archivos'].values():
        check(disks['directorio']+'/'+item['archivo'], item['sha256_gz'])
    monitoring = json.loads((ROOT/'datos/respaldos/monitoreo/ultimo.json').read_text(encoding='utf-8'))
    check(monitoring['directorio']+'/monitoreo.tar.gz', monitoring['resultado']['sha256'])
    kubernetes = json.loads((ROOT/'config/kubernetes/local.json').read_text(encoding='utf-8'))
    check('herramientas/k3d/'+kubernetes['k3d_version']+'/k3d.exe', kubernetes['k3d_sha256'])
    return {'aprobado': True, 'fecha_utc': datetime.now(timezone.utc).isoformat(),
            'archivos_sha256_comprobados': checked, 'imagenes_docker': len(manifest['imagenes']),
            'discos': len(disks['archivos']), 'sql': sql['archivo'], 'monitoreo': monitoring['directorio']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('accion', choices=['verificar', 'iniciar'])
    parser.add_argument('--modo', choices=['kubernetes', 'compose'], default='kubernetes')
    args = parser.parse_args()
    proof = verify()
    evidence = ROOT/'evidencias/portabilidad'
    evidence.mkdir(parents=True, exist_ok=True)
    identifier = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    (evidence/('preflight-'+identifier+'.json')).write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(proof, ensure_ascii=False), flush=True)
    if args.accion == 'verificar':
        return
    if platform.system() != 'Windows' or sys.maxsize <= 2**32:
        raise RuntimeError('El arranque incluido está probado para Windows x64 con Docker Desktop/WSL2. No afirmar soporte de otros sistemas.')
    info = images.command('info', '--format', '{{json .}}')
    docker = json.loads(info.stdout)
    if docker['OSType'] != 'linux' or docker['Architecture'] not in ('x86_64', 'amd64'):
        raise RuntimeError('Cambiar Docker Desktop a contenedores Linux/amd64.')
    minimum = 3.5 if args.modo == 'kubernetes' else 1.5
    if docker['MemTotal'] < minimum*1024**3:
        raise RuntimeError(f'Docker necesita al menos {minimum} GiB para este modo; no se modifica WSL automáticamente.')
    images.prepare()
    if args.modo == 'kubernetes':
        import kubernetes_local
        kubernetes_local.start(rebuild=False)
    else:
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        str(ROOT/'scripts/iniciar-local.ps1'), '-SinReconstruir'], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()

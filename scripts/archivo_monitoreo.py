"""Copia consistente de volumenes DETENIDOS; ejecutar en contenedor auxiliar."""

import hashlib
import json
import os
from pathlib import Path
import sys
import tarfile

directory = Path(sys.argv[2])
archive = directory / "monitoreo.tar.gz"
manifest_path = directory / "archivos.json"


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""): checksum.update(chunk)
    return checksum.hexdigest()


if sys.argv[1] == "exportar":
    files = {}
    with tarfile.open(archive, "w:gz", compresslevel=3) as output:
        for service in ("prometheus", "grafana"):
            root = Path("/fuentes") / service
            for path in sorted(root.rglob("*")):
                relative = service + "/" + path.relative_to(root).as_posix()
                assert not path.is_symlink(), "Revisar enlace antes de archivar: " + relative
                output.add(path, arcname=relative, recursive=False)
                if path.is_file():
                    stat = path.stat()
                    files[relative] = {"sha256": digest(path), "bytes": stat.st_size,
                        "uid": stat.st_uid, "gid": stat.st_gid, "modo": stat.st_mode & 0o777}
    manifest = {"archivos": files, "sha256_tar_gz": digest(archive), "bytes_tar_gz": archive.stat().st_size,
        "consistencia": "Prometheus y Grafana detenidos antes de copiar; incluye TSDB/WAL y SQLite completos."}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"archivos": len(files), "bytes_comprimidos": archive.stat().st_size, "sha256": manifest["sha256_tar_gz"]}))
elif sys.argv[1] == "restaurar":
    manifest = json.loads(manifest_path.read_text())
    assert digest(archive) == manifest["sha256_tar_gz"]
    for service in ("prometheus", "grafana"):
        assert not list((Path("/destinos") / service).iterdir()), "Restaurar solo en volumen nuevo/vacio."
    with tarfile.open(archive, "r:gz") as source:
        for item in source.getmembers():
            path = Path(item.name)
            assert not path.is_absolute() and ".." not in path.parts
            assert path.parts[0] in {"prometheus", "grafana"} and (item.isfile() or item.isdir())
        source.extractall("/destinos", filter="data")
    for name, properties in manifest["archivos"].items():
        path = Path("/destinos") / name
        assert path.stat().st_size == properties["bytes"] and digest(path) == properties["sha256"]
        os.chown(path, properties["uid"], properties["gid"]); path.chmod(properties["modo"])
    # Directorios creados por la extraccion deben permitir escribir a ambos usuarios originales.
    for service, uid in (("prometheus", 65534), ("grafana", 472)):
        for path in [Path("/destinos") / service, *(Path("/destinos") / service).rglob("*")]:
            if path.is_dir(): os.chown(path, uid, 0); path.chmod(0o775)
    print(json.dumps({"restaurado": True, "archivos_sha256_iguales": len(manifest["archivos"])}))
else:
    raise ValueError("Accion desconocida")

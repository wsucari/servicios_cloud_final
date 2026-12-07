"""Llena únicamente el volumen de prueba de 8 MiB; conserva el archivo generado."""
import errno
import hashlib
import json
import os
from pathlib import Path

root = Path("/destino")
marker = json.loads((root/".inudi-cuota.json").read_text())
assert marker["rol"] == "prueba" and marker["mib"] == 8
assert os.major(root.stat().st_dev) == 7 and os.minor(root.stat().st_dev) == 305
target = root/"data/llenado.bin"
initial = target.stat().st_size if target.exists() else 0
written = 0; code = None
with target.open("ab", buffering=0) as file:
    try:
        for _ in range(16): written += file.write(bytes(1024**2))
    except OSError as error:
        code = error.errno
assert code == errno.ENOSPC and 0 < target.stat().st_size < 8*1024**2
os.sync()
print(json.dumps({"aprobado": True, "cuota_mib": 8, "error": "ENOSPC", "errno": code,
    "bytes_previos_conservados": initial, "bytes_archivo_conservado": target.stat().st_size,
    "capacidad_util_bytes": os.statvfs(root).f_blocks*os.statvfs(root).f_frsize,
    "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    "limite_en_bloque_real": True, "datos_de_negocio_afectados": False}))

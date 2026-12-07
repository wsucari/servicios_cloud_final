"""Cobertura, enlaces y fidelidad de binarios antes del commit."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.relative_to(ROOT).parts]
assert not any(p.name == ".gitignore" for p in files)
assert not any(p.stat().st_size > 100*1024**2 for p in files)
links = 0
for p in files:
    if p.suffix == ".py":
        ast.parse(p.read_text(encoding="utf-8-sig"))
    if p.suffix == ".md":
        for match in re.finditer(r"\[[^\]]*\]\(([^)\n]+)\)", p.read_text(encoding="utf-8-sig")):
            target = match[1].strip().strip("<>")
            if re.match(r"(?:https?|mailto|plugin|app):|^#", target):
                continue
            assert (p.parent/unquote(target.split("#")[0])).exists(), (str(p), target)
            links += 1
index = {}
output = subprocess.run(["git", "ls-files", "--stage", "-z"], cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout
for record in output.split(b"\0"):
    if record:
        header, path = record.split(b"\t", 1)
        mode, digest, stage = header.decode().split()
        assert stage == "0"
        index[path.decode("utf-8")] = digest
physical = {p.relative_to(ROOT).as_posix(): p for p in files}
assert set(physical) == set(index), {"fuera_del_indice": sorted(set(physical)-set(index)), "solo_indice": sorted(set(index)-set(physical))}
binary = {".pdf", ".png", ".jpg", ".jpeg", ".gz", ".db", ".sqlite", ".sqlite3", ".zip", ".tar", ".exe", ".sql", ".docx", ".pptx", ".xlsx"}
checked = 0
for name, p in physical.items():
    with p.open("rb") as stream: prefix = stream.read(8192)
    if p.suffix.lower() in binary or b"\0" in prefix:
        raw = p.read_bytes()
        digest = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        assert digest == index[name], name
        checked += 1
report = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "archivos_fisicos": len(physical), "archivos_en_indice": len(index),
          "mib_fisicos": sum(p.stat().st_size for p in files)/1024**2, "enlaces_locales_validos": links,
          "binarios_y_sql_identicos_al_indice": checked, "sin_gitignore": True, "sin_archivos_mayores_100_mib": True,
          "sintaxis_python": True, "aprobado": True}
# Se escribe el resultado después del conteo; existe antes de la auditoría definitiva.
(ROOT / "evidencias/cuotas/auditoria-archivos.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))

"""Aplica migraciones versionadas sin reiniciar datos; valida SHA-256 e idempotencia."""

import hashlib
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import base_datos


def migrate():
    config = base_datos.settings()

    def execute(sql):
        return base_datos.database_command(
            "psql", "-X", "-At", "-v", "ON_ERROR_STOP=1",
            "-U", config["POSTGRES_USER"], "-d", config["POSTGRES_DB"],
            input_data=sql.encode("utf-8"),
        ).decode("utf-8").strip()

    existing = {}
    if execute("SELECT to_regclass('public.esquema_migraciones') IS NOT NULL;") == "t":
        existing = json.loads(execute(
            "SELECT COALESCE(json_object_agg(archivo, sha256), '{}'::json) FROM esquema_migraciones;"
        ))
    files = sorted((base_datos.ROOT / "infraestructura/local/postgres/migraciones").glob("*.sql"))
    prepared = []
    for file_path in files:
        if not re.fullmatch(r"[0-9]{3}_[a-z0-9_]+\.sql", file_path.name):
            raise ValueError("Nombre de migracion invalido: " + file_path.name)
        content = file_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        checksum = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if file_path.name in existing and existing[file_path.name] != checksum:
            raise ValueError("Una migracion ya aplicada fue modificada: " + file_path.name)
        if "$inudi_migracion$" in content:
            raise ValueError("La migracion contiene un delimitador reservado.")
        prepared.append((file_path.name, content, checksum))
    pending = [name for name, _, _ in prepared if name not in existing]
    previous_backup = base_datos.backup() if pending else None

    for name, content, checksum in prepared:
        execute(f"""
BEGIN;
SELECT pg_advisory_xact_lock(20261204);
CREATE TABLE IF NOT EXISTS esquema_migraciones (
    archivo text PRIMARY KEY,
    sha256 char(64) NOT NULL,
    fecha timestamptz NOT NULL DEFAULT now()
);
DO $inudi_migracion$
DECLARE stored_checksum text;
BEGIN
    SELECT sha256 INTO stored_checksum FROM esquema_migraciones WHERE archivo = '{name}';
    IF stored_checksum IS NOT NULL THEN
        IF stored_checksum <> '{checksum}' THEN
            RAISE EXCEPTION 'La migracion aplicada fue modificada: {name}';
        END IF;
    ELSE
        {content}
        INSERT INTO esquema_migraciones (archivo, sha256) VALUES ('{name}', '{checksum}');
    END IF;
END;
$inudi_migracion$;
COMMIT;
""")
    result = {
        "aplicadas": pending,
        "verificadas": [name for name, _, _ in prepared],
        "respaldo_previo": previous_backup["archivo"] if previous_backup else None,
    }
    print(json.dumps(result, ensure_ascii=False))
    return result


if __name__ == "__main__":
    try:
        migrate()
    except (OSError, ValueError, RuntimeError) as error:
        print("Error de migracion: " + str(error), file=sys.stderr)
        sys.exit(1)

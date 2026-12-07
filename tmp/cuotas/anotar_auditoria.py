from pathlib import Path
import json
p=Path('docs/BITACORA.md');s=p.read_text(encoding='utf-8');i=s.index('\n## Plantilla para nuevas sesiones');a=json.loads(Path('evidencias/cuotas/auditoria-archivos.json').read_text(encoding='utf-8'))
entry=f'''
- [Cobertura y fidelidad](../evidencias/cuotas/auditoria-archivos.json): **{a['archivos_fisicos']} archivos físicos/{a['archivos_en_indice']} incluidos**, **{a['mib_fisicos']:.2f} MiB**, **{a['enlaces_locales_validos']} enlaces locales** válidos y **{a['binarios_y_sql_identicos_al_indice']} binarios/SQL** idénticos al índice; sin `.gitignore`, archivos omitidos ni mayores de 100 MiB. Sintaxis Python, JavaScript y PowerShell comprobadas. El primer control se ejecutó después de crear su propio archivo de salida, aún no preparado; se conserva ese fallo y se volvió a forzar la inclusión completa antes de aprobar.
- Revisión de espacios aprobada para código, configuración y documentación escritos. Los logs/capturas de HTML originales conservan espacios finales del productor; no se alteran evidencias para silenciar un aviso de formato. [Salida de cobertura](../evidencias/cuotas/auditoria-versionado.txt). Preparación del sincronizador completada con SQL/monitoreo/discos y reanudación correctos. La subida se comprueba comparando `git rev-parse HEAD` y `git ls-remote origin refs/heads/main`, sin modificar remoto, historial ni exclusiones.
'''
p.write_text(s[:i]+entry+s[i:],encoding='utf-8')

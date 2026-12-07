from pathlib import Path

def change(name,old,new):
 p=Path(name); s=p.read_text(encoding='utf-8'); assert old in s,(name,old); p.write_text(s.replace(old,new),encoding='utf-8')
change('docs/ARQUITECTURA.md','Capturas Grafana y auditoría visual del DAG Spark UI siguen pendientes.','Se completaron [capturas reales Grafana y DAG Spark UI](../evidencias/capturas/README.md). Los datos persistentes ahora usan [discos ext4 acotados y TBF/IFB](CUOTAS_DISCO_Y_RED.md); la base principal sigue siendo única.')
change('docs/CONFIGURACION.md','Diez paneles; consulta de dos series por API probada, revisión visual pendiente.','Diez paneles; consultas y capturas reales revisadas. Discos y tasas según [cuotas](CUOTAS_DISCO_Y_RED.md).')
for name in ['docs/MONITOREO_LOCAL.md','docs/ANALITICA_Y_REPORTES.md','docs/CONFIGURACION.md','docs/KUBERNETES_LOCAL.md']:
 p=Path(name)
 with p.open('a',encoding='utf-8') as f:
  f.write('\n## Actualización de cuotas y capturas\n\nLas menciones anteriores a capturas pendientes describen el estado histórico. Ahora están [capturadas y revisadas](../evidencias/capturas/README.md). Se usan [discos de capacidad fija y cuotas de red](CUOTAS_DISCO_Y_RED.md), con exportación de logs/artefactos y respaldo de imágenes consistente integrado en el sincronizador. Mantener operación por turnos; no ejecutar directamente Compose sin preparar los dispositivos.\n')
p=Path('docs/RECURSOS_Y_RECUPERACION_LOCAL.md')
s=p.read_text(encoding='utf-8'); s=s.replace('CPU/RAM/PIDs tienen cuotas observadas. **No hay cuota de espacio por volumen, IOPS ni ancho de banda por servicio.**','Estado histórico del paso 4: CPU/RAM/PIDs tenían cuotas observadas y faltaban límites de disco/red. Ahora se implementaron [capacidad ext4 y velocidad TBF verificadas](CUOTAS_DISCO_Y_RED.md). No se configuró cuota de IOPS. En aquella medición,')
s=s.replace('R03 de la rúbrica sigue parcial.','Esa brecha de capacidad/tasa fue abordada en la actualización de cuotas.')
p.write_text(s,encoding='utf-8')
p=Path('AGENTS.md')
with p.open('a',encoding='utf-8') as f:
 f.write('\n## Discos y red acotados\n\n- Preparar `scripts/cuotas_local.py preparar` antes de iniciar los servicios. Discos ext4 fijos en Docker; abortar si un loop reservado está ocupado por otro origen. Conservar volúmenes anteriores. No iniciar el nodo con logs sobre una carpeta ordinaria: verificar marcador y dispositivo real.\n- El sincronizador archiva imágenes completas con todos los consumidores detenidos y discos desmontados, además de SQL, logs y monitoreo. Nunca comprimir una imagen de PostgreSQL montada/activa. Mantener `datos/respaldos/cuotas/ultimo.json` y verificar las huellas de compresión/original.\n- Spark usa el disco de 1 GiB; preparar y exportar cada ejecución al repositorio, incluidos temporales. Su tmpfs requiere `exec` para bibliotecas JNI; no atribuir esa excepción a los servicios web.\n- Capturas: usuario autorizó Playwright sin interfaz únicamente en Grafana `http://127.0.0.1:3010` y Spark UI `http://127.0.0.1:18080`. No extender esa autorización a otras direcciones.\n')

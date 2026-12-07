from pathlib import Path
changes={
 'docs/CONFIGURACION.md':[
 ('Volumen: `inudi-local-postgres`','Volumen actual: `inudi-cuota-postgres`, subdirectorio `data/`; original `inudi-local-postgres` conservado'),
 ('Logs por pod en `datos/logs/kubernetes/`, montados en `/var/inudi/logs` del nodo. No hay cuota de espacio del hostPath, IOPS o tasa de red, ni límite de PIDs por pod configurado.','Logs por pod en disco ext4 de 64 MiB montado en `/var/inudi/cuotas/api`; exportación a `datos/logs/kubernetes/`. API limitada a 5 Mb/s por sentido y 48 MiB efímeros por pod. No se impuso cuota de IOPS ni PIDs por pod.'),
 ('renderizado/capturas siguen pendientes.','renderizado y [capturas reales](../evidencias/capturas/README.md) comprobados posteriormente.')],
 'docs/KUBERNETES_LOCAL.md':[
 ('No se impuso límite de PIDs por pod, cuota de disco del hostPath ni tasa de red; `pids.max` era `max` e `io.max` estaba vacío. R03 sigue parcial.','En la medición original no había cuota de disco/red. La actualización usa disco API de 64 MiB, 48 MiB efímeros por pod y TBF/IFB a 5 Mb/s. No se impuso límite de PIDs por pod ni IOPS; `pids.max` era `max` e `io.max` estaba vacío. [Pruebas actuales](CUOTAS_DISCO_Y_RED.md).'),
 ('PostgreSQL sigue en `inudi-local-postgres`, fuera del nodo Kubernetes.','PostgreSQL utiliza `inudi-cuota-postgres` (512 MiB), fuera del nodo Kubernetes; el volumen anterior `inudi-local-postgres` se conserva detenido.')],
 'docs/MONITOREO_LOCAL.md':[
 ('Volúmenes activos `inudi-monitoreo-prometheus` y `inudi-monitoreo-grafana`.','Volúmenes activos `inudi-cuota-prometheus` y `inudi-cuota-grafana`, 512/128 MiB y subdirectorio `data/`; los anteriores se conservan.'),
 ('inspección visual/capturas Grafana siguen pendientes por la limitación de control del navegador.','la inspección visual se completó posteriormente con autorización para Playwright; [capturas reales](../evidencias/capturas/README.md).'),
 ('Renderizado y capturas reales siguen pendientes.','Renderizado y capturas reales fueron comprobados posteriormente; [evidencias](../evidencias/capturas/README.md).')],
 'docs/SINCRONIZACION.md':[
 ('Si no existe el volumen `inudi-local-postgres`, el arranque restaura el último SQL versionado. Si el volumen ya existe, se conservan sus datos.','Primero se preparan los discos acotados y se restauran sus imágenes desde `datos/respaldos/cuotas/ultimo.json` si faltan. Si el disco PostgreSQL aún está vacío, el arranque restaura el SQL versionado; si contiene datos, los conserva.' )],
 'docs/TECNOLOGIA_Y_LINEAMIENTOS.md':[
 ('Paso 7 probado por API y recursos medidos; inspección visual/capturas pendientes.','Paso 7 probado por API, recursos medidos y capturas reales revisadas.')],
 'docs/ANALITICA_Y_REPORTES.md':[
 ('Inspección visual/capturas del panel pendientes.','[Capturas del panel completadas](../evidencias/capturas/README.md).'),
 ('## Evidencia visual del DAG pendiente','## Evidencia visual del DAG completada'),
 ('R06 se precisa como evidencia visual parcial; falta abrir una ejecución o historial válido, revisar su DAG y capturarlo.','Posteriormente se abrió el historial válido de la ejecución conservada y se capturó/revisó su DAG; [evidencias](../evidencias/capturas/README.md).')]
}
for name,pairs in changes.items():
 p=Path(name); s=p.read_text(encoding='utf-8')
 for old,new in pairs:
  assert old in s,(name,old)
  s=s.replace(old,new)
 p.write_text(s,encoding='utf-8')
p=Path('docs/SINCRONIZACION.md')
with p.open('a',encoding='utf-8') as f:f.write('\nEl sincronizador también detiene escrituras, desmonta los discos acotados y comprime sus imágenes completas con SHA-256; después reanuda los servicios previamente activos. No debe ejecutarse con Spark/historial activos. [Cuotas y recuperación](CUOTAS_DISCO_Y_RED.md).\n')

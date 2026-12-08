from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path.cwd()
items=[
(1,'Oferta de cursos','evidencias/presentacion/cursos-completo.jpg','captura'),
(2,'Arquitectura ejecutada','evidencias/informe/figuras/arquitectura-servicios.png','diagrama'),
(3,'Modelo de información','evidencias/informe/figuras/modelo-informacion.png','diagrama'),
(4,'Flujo de análisis','evidencias/informe/figuras/flujo-analitico.png','diagrama'),
(5,'Infraestructura física propuesta','evidencias/diseno/figuras/topologia-fisica.png','diagrama'),
(6,'Rack y continuidad propuestos','evidencias/diseno/figuras/rack-y-energia.png','diagrama'),
(7,'Alternativa cloud de referencia','evidencias/diseno/figuras/topologia-cloud.png','diagrama'),
(8,'Costo acumulado a 36 meses','evidencias/diseno/figuras/comparacion-costos.png','gráfico de cálculo'),
(9,'Directorio de alumnos','evidencias/presentacion/alumnos.jpg','captura'),
(10,'Registro de matrícula','evidencias/presentacion/formulario-matricula.jpg','captura'),
(11,'Consulta de matrículas','evidencias/presentacion/matriculas.jpg','captura'),
(12,'Reporte del corte operativo','evidencias/presentacion/reportes-actualizado.jpg','captura'),
(13,'DAG de la ejecución conservada','evidencias/capturas/spark/03-dag.png','captura de elemento UI'),
(14,'Grafana: indicadores y recursos','evidencias/capturas/grafana/01-panel-superior.png','captura'),
(15,'Grafana: respuestas y seguimiento','evidencias/capturas/grafana/02-panel-inferior.png','captura'),
(16,'Réplicas y servicio durante la prueba','evidencias/carga/20261207T183318730499Z/figuras/comportamiento-servicios.png','gráfico de medición'),
(17,'Latencia y errores observados','evidencias/carga/20261207T183318730499Z/figuras/respuestas-y-latencia.png','gráfico de medición'),
(18,'CPU del nodo durante el tráfico','evidencias/carga/20261207T183318730499Z/figuras/cpu-del-nodo.png','gráfico de medición')]
manifest={'fecha_utc':datetime.now(timezone.utc).isoformat(),'destino':'Informe redactado en el chat; marcadores [[imagen N]]','figuras':[]}
lines=['# Inventario de imágenes para el informe','','La numeración corresponde a los marcadores del texto solicitado por chat. Capturas y gráficos se distinguen por su procedencia; no son nuevas mediciones.','','| Imagen | Contenido | Tipo | Archivo |','| --- | --- | --- | --- |']
for n,title,file,kind in items:
 p=root/file;assert p.is_file();digest=hashlib.sha256(p.read_bytes()).hexdigest()
 manifest['figuras'].append({'numero':n,'titulo':title,'archivo':file,'tipo':kind,'sha256':digest})
 lines.append(f'| {n} | {title} | {kind} | [Ver imagen](../{file}) |')
lines += ['','Las tres figuras de arquitectura/modelo/flujo son diagramas elaborados desde la configuración y el esquema. Fuente reproducible: [diagramas_informe.py](../scripts/diagramas_informe.py). Se revisaron sus PNG. Los diagramas empresariales y sus costos mantienen los supuestos/precios del 7 de diciembre de 2026; no son infraestructura instalada.','','Las capturas de pantalla reflejan sus cortes históricos. Grafana es anterior a las cuotas definitivas; su indicador de disponibilidad es estado de la sonda. El DAG corresponde al trabajo 31 del análisis conservado; el reporte mantiene 35 matrículas y el cierre transaccional tiene 36. Los gráficos de carga son anteriores a la implantación de las cuotas de disco/red.','','La guía se contrastó en sus cinco capítulos de informe. El texto se prepara para su entrega en el chat; no se generó PDF/DOCX ni se certificó una paginación final. El número definitivo de páginas depende de la maquetación y de insertar estas imágenes con tamaño legible.']
(root/'docs/IMAGENES_INFORME.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(root/'evidencias/informe/imagenes.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
backup=json.loads((root/'datos/respaldos/ultimo.json').read_text(encoding='utf-8'))
assert hashlib.sha256((root/backup['archivo']).read_bytes()).hexdigest()==backup['sha256']
restored=json.loads((root/'evidencias/cuotas/restauracion-sql-ultimo.json').read_text(encoding='utf-8'));assert restored['aprobado'] and restored['respaldo']['sha256']==backup['sha256']
p=root/'docs/BITACORA.md';s=p.read_text(encoding='utf-8');i=s.index('\n## Plantilla para nuevas sesiones')
entry=f'''
## 2026-12-08 - Preparación del informe solicitado por chat

- Solicitud: redactar el informe completo en la conversación, con desarrollo extenso, lenguaje natural, estructura de la guía y marcadores numerados; mostrar después las imágenes para copiar al documento. Se conserva la exclusión de anotaciones internas en entregables y el alcance realmente ejecutado.
- Guía original contrastada con extracción conservada y lectura visual de sus páginas 2/3: cinco capítulos principales, seguidos de referencias y anexos. Revisados índice, esquema SQL, configuración, mediciones, cortes analíticos, protocolo de carga, restauraciones y cálculo empresarial. No se ejecutaron nuevas pruebas ni se cambiaron servicios, base de datos o parámetros de operación.
- Se prepararon tres diagramas técnicos reproducibles (arquitectura ejecutada, modelo de información y flujo analítico), PNG/SVG, en [figuras del informe](../evidencias/informe/figuras/), revisados visualmente. No son capturas de servicios. Las imágenes originales se conservaron sin editar.
- [Inventario de 18 imágenes](IMAGENES_INFORME.md) y [manifiesto con huellas](../evidencias/informe/imagenes.json). Diferenciar capturas de gráficos calculados, ejecución histórica de nueva ejecución, y propuesta empresarial de infraestructura instalada. No reutilizar imágenes antiguas con etiquetas de preparación; no añadir datos administrativos ni referencias a asistentes al informe.
- El texto se entrega por chat por petición expresa. No se generó un PDF/DOCX ni se afirmó una paginación final verificada; la composición deberá conservar legibilidad de las imágenes. Informe escrito y formato final son estados distintos.
- Esta sesión solo modificó documentación/figuras; no operó ni cambió datos de negocio. Se validó el SHA del respaldo `{backup['archivo']}`, `{backup['sha256']}`, coincidente con la restauración independiente ya aprobada. Se conservan los respaldos completos y evidencias anteriores; no se creó un volcado distinto para una tarea documental sin escrituras.
'''
p.write_text(s[:i]+entry+s[i:],encoding='utf-8')

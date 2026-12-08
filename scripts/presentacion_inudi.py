"""Composición reproducible de diez diapositivas para importar en Canva."""
from __future__ import annotations

import html
import json
import os
from pathlib import Path

from PIL import Image
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'entregables/presentacion'
OUT.mkdir(parents=True, exist_ok=True)
PDF = OUT / 'Diapositivas - Proyecto Final.pdf'
W, H = 960, 540
INK, GREEN, MINT = '#19303B', '#216E60', '#D6EAE0'
MUTED, LINE = '#48616B', '#DCE6E3'
win_fonts = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
fallback = Path(rl_config.__file__).parent / 'fonts'
for name, win, bundled in [('INUDI', 'arial.ttf', 'Vera.ttf'), ('INUDI-Bold', 'arialbd.ttf', 'VeraBd.ttf')]:
    font = win_fonts / win
    pdfmetrics.registerFont(TTFont(name, str(font if font.exists() else fallback / bundled)))

c = canvas.Canvas(str(PDF), pagesize=(W, H), pageCompression=1)
c.setTitle('INUDI Perú | Gestión de matrículas y análisis de actividad')
c.setAuthor('INUDI Perú')
c.setSubject('Gestión académica, arquitectura de servicios y continuidad operativa')
c.setCreator('INUDI Perú')
IMAGES = {
    'cursos': 'evidencias/presentacion/cursos-completo.jpg',
    'modelo': 'evidencias/informe/figuras/modelo-informacion.png',
    'arquitectura': 'evidencias/informe/figuras/arquitectura-servicios.png',
    'spark': 'evidencias/capturas/spark/03-dag.png',
    'grafana': 'evidencias/capturas/grafana/01-panel-superior.png',
    'carga': 'evidencias/carga/20261207T183318730499Z/figuras/comportamiento-servicios.png',
    'fisica': 'evidencias/diseno/figuras/topologia-fisica.png',
    'costos': 'evidencias/diseno/figuras/comparacion-costos.png',
}
used = []


def box(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H-y-h, w, h, fill=1, stroke=0)


def text(value, x, y, width, size=20, color=INK, bold=False, leading=None):
    style = ParagraphStyle('inudi', fontName='INUDI-Bold' if bold else 'INUDI',
                           fontSize=size, leading=leading or size*1.2,
                           textColor=HexColor(color), spaceAfter=0)
    p = Paragraph(html.escape(value).replace('\n', '<br/>'), style)
    _, h = p.wrap(width, H)
    assert y+h <= H-12, (value, y, h)
    p.drawOn(c, x, H-y-h)
    return h


def image(key, x, y, w, h, crop=None):
    path = ROOT / IMAGES[key]
    with Image.open(path) as im:
        iw, ih = im.size
    l, t, r, b = crop or (0, 0, iw, ih)
    assert 0 <= l < r <= iw and 0 <= t < b <= ih, (key, (iw, ih), crop)
    s = min(w/(r-l), h/(b-t))
    dw, dh = (r-l)*s, (b-t)*s
    dx, dy = x+(w-dw)/2, y+(h-dh)/2
    c.saveState()
    clip = c.beginPath()
    clip.rect(dx, H-dy-dh, dw, dh)
    c.clipPath(clip, stroke=0)
    c.drawImage(str(path), dx-l*s, H-dy-(ih-t)*s, width=iw*s, height=ih*s, mask='auto')
    c.restoreState()
    used.append({'pagina': c.getPageNumber(), 'imagen': IMAGES[key], 'recorte_px': [l,t,r,b]})


def start(title):
    box(0, 0, W, H, '#FFFFFF')
    text('INUDI Perú', 40, 18, 400, 11, GREEN, True)
    text(title, 40, 45, 880, 31, INK, True, leading=35)
    box(40, 123, 48, 3, GREEN)


def footer(value, page):
    box(40, 488, 880, 1, LINE)
    text(value, 40, 499, 835, 10, MUTED, leading=12)
    text(str(page), 901, 499, 20, 10, MUTED)


def metric(value, label, x, y, width=260, size=30):
    text(value, x, y, width, size, GREEN, True)
    text(label, x, y+size+9, width, 15, MUTED)


# 1. Portada: captura original, sin reconstrucción de su interfaz.
box(0, 0, W, H, '#F5F8F7')
box(0, 0, 315, H, INK)
text('INUDI Perú', 32, 100, 255, 40, '#FFFFFF', True)
box(34, 164, 45, 4, '#7CC5A6')
text('Gestión de matrículas y análisis de actividad', 32, 197, 251, 28, '#D6EAE0', True, 34)
text('Arquitectura de servicios y continuidad operativa', 32, 389, 251, 18, '#FFFFFF')
image('cursos', 336, 96, 603, 349)
c.showPage()

# 2. Integridad: figura completa en sus entidades; solo se enmarca su encabezado.
start('Una matrícula válida se registra una sola vez')
image('modelo', 40, 140, 880, 272, crop=(35, 270, 1880, 1070))
text('8 intentos concurrentes: 1 registro y 7 conflictos controlados', 40, 430, 880, 23, GREEN, True)
footer('Datos simulados. Correo normalizado y matrícula única por alumno/curso en PostgreSQL.', 2)
c.showPage()

# 3. Arquitectura: todos los componentes y sus conexiones reales.
start('Dos réplicas comparten una base PostgreSQL')
image('arquitectura', 40, 140, 880, 329, crop=(35, 235, 1835, 1010))
footer('Una PC física. Matrículas y Spark operan por turnos. PostgreSQL sin conmutación automática.', 3)
c.showPage()

# 4. DAG: únicamente se excluye el margen blanco derecho vacío.
start('Spark distribuyó el análisis entre dos ejecutores')
image('spark', 40, 143, 548, 326, crop=(0, 0, 900, 748))
metric('100 000', 'matrículas generadas', 625, 151, 285)
metric('200 000', 'solicitudes generadas', 625, 250, 285)
metric('32/32', 'particiones en caché', 625, 349, 285)
footer('Datos sintéticos separados del corte operativo, contrastados con una referencia. Una PC física.', 4)
c.showPage()

# 5. Panel superior real: conserva métricas, ejes, series y leyendas CPU/RAM.
start('Grafana permite observar el estado del servicio')
text('Prometheus cada 15 s  |  6 objetivos monitorizados  |  10 paneles', 40, 142, 880, 19, GREEN, True)
image('grafana', 40, 184, 880, 285, crop=(0, 55, 1600, 665))
footer('Captura anterior a las cuotas finales. La disponibilidad es el estado de la sonda HTTP, no un SLA.', 5)
c.showPage()

# 6. Se muestran los dos paneles superiores originales, sin alterar sus leyendas.
start('Las lecturas continuaron durante el fallo de un pod')
image('carga', 40, 138, 880, 260, crop=(0, 65, 2360, 755))
metric('2 700', 'lecturas', 40, 408, 260, 26)
metric('0', 'errores inesperados', 342, 408, 260, 26)
metric('16,668 s', 'recuperación del pod', 644, 408, 276, 26)
footer('12 solicitudes/s; escalado 2 → 3 → 2. Prueba anterior a las cuotas finales; fallo de un pod, no de la PC.', 6)
c.showPage()

# 7. Tabla y resultados con texto nativo.
start('Discos acotados y respaldos recuperables')
box(40, 151, 440, 39, INK)
text('Servicio', 54, 160, 240, 16, '#FFFFFF', True)
text('MiB', 374, 160, 90, 16, '#FFFFFF', True)
for i, (name, value) in enumerate([('PostgreSQL', '512'), ('Prometheus', '512'), ('Grafana', '128'), ('Logs de API', '64'), ('Spark', '1 024')]):
    y = 190+i*49
    if i % 2 == 0:
        box(40, y, 440, 49, '#F0F6F3')
    text(name, 54, y+12, 290, 19)
    text(value, 374, y+12, 95, 19, GREEN, True)
text('6 imágenes de disco restauradas y verificadas', 531, 158, 383, 25, GREEN, True)
text('SQL, métricas y paneles conservados', 531, 271, 383, 23, INK, True)
text('API: 5 Mbit/s de límite\n≈ 4,79 Mbit/s medidos', 531, 371, 383, 20, MUTED)
footer('Copias independientes en esta PC; discos archivados detenidos y desmontados. Capacidad nominal.', 7)
c.showPage()

# 8. Diseño físico, distinto de la arquitectura realmente ejecutada.
start('Tres hosts sostienen la propuesta empresarial')
image('fisica', 40, 137, 880, 300, crop=(120, 210, 1790, 1070))
text('Por host: 8 núcleos físicos y 64 GiB. Ante un fallo se pausa Spark.', 40, 438, 880, 17, GREEN, True)
text('Pico IT: 900 W  |  UPS A/B  |  Climatización: 2 × 9 000 BTU/h', 40, 466, 880, 13, MUTED)
footer('Diseño no instalado. Capacidad virtual: 24 vCPU/96 GiB. Demanda normal estimada: 17,5 vCPU/75 GiB.', 8)
c.showPage()

# 9. Estimación económica, conserva curvas, unidades y leyenda originales.
start('Cloud tiene menor costo estimado a 36 meses')
metric('USD 76 767,31', 'Infraestructura física', 40, 166, 282, 25)
metric('USD 55 708,91', 'Cloud de referencia', 40, 264, 282, 25)
metric('USD 21 058,40', 'Diferencia estimada', 40, 362, 282, 25)
image('costos', 331, 151, 589, 302, crop=(0, 125, 1960, 1020))
text('Referencia: tres VM Azure en zonas distintas y respaldo de objetos.', 40, 461, 880, 13, MUTED)
footer('USD al 7 dic. 2026, antes de impuestos/transporte; sujetos a cotización. Alternativas no desplegadas.', 9)
c.showPage()

# 10. Conclusiones respaldadas por las pruebas conservadas.
start('Integridad y recuperación comprobadas')
conclusions = [
    ('01', 'La base de datos impide matrículas duplicadas.'),
    ('02', 'Las lecturas continuaron durante el reemplazo de un pod.'),
    ('03', 'Los respaldos recuperan datos y observabilidad.'),
]
for i, (n, value) in enumerate(conclusions):
    x = 40+i*304
    text(n, x, 164, 264, 27, GREEN, True)
    box(x, 207, 264, 2, LINE)
    text(value, x, 231, 264, 23, INK, True, 29)
box(40, 382, 880, 77, '#EAF3EE')
text('Evolución técnica', 55, 392, 840, 16, GREEN, True)
text('Autenticación, conmutación de PostgreSQL y pruebas con varios hosts.', 55, 419, 840, 18)
footer('Resultados con datos simulados en una PC. Infraestructura empresarial y cloud como diseño comparativo.', 10)
c.showPage()
c.save()

reader = PdfReader(str(PDF))
assert len(reader.pages) == 10
content = '\n'.join(page.extract_text() for page in reader.pages)
for forbidden in ['laboratorio local', 'prototipo académico', 'Servicios Cloud', 'Nota:', 'No afirmar', 'asistente', '[[imagen']:
    assert forbidden.casefold() not in content.casefold(), forbidden
assert len(used) == 8
manifest = {'archivo': PDF.relative_to(ROOT).as_posix(), 'paginas': len(reader.pages),
            'imagenes': used, 'textos_prohibidos_ausentes': True, 'datos_simulados': True}
(ROOT / 'evidencias/presentacion-canva/composicion.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
(ROOT / 'evidencias/presentacion-canva/texto-fuente.txt').write_text(content, encoding='utf-8')
print(json.dumps(manifest, ensure_ascii=False))

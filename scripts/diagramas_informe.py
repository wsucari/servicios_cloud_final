"""Diagramas técnicos del sistema, derivados de su configuración y esquema."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR'] = str(ROOT/'tmp/graficos/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT=ROOT/'evidencias/informe/figuras'
OUT.mkdir(parents=True,exist_ok=True)
INK='#20344a';BLUE='#e7eff8';GREEN='#e5f2ed';SAND='#fff2d8';LINE='#6d879d'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.hashsalt':'inudi-informe'})

def canvas(title,subtitle):
    fig,ax=plt.subplots(figsize=(13,8)); ax.set_xlim(0,13);ax.set_ylim(0,8);ax.axis('off')
    fig.patch.set_facecolor('white')
    ax.text(.1,7.7,title,color=INK,fontsize=17 if len(title)>40 else 20,weight='bold',va='top')
    ax.text(.1,7.13,subtitle,color='#526579',fontsize=11,va='top')
    return fig,ax

def box(ax,x,y,w,h,text,color=BLUE,size=11):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',facecolor=color,edgecolor=LINE,linewidth=1.3))
    ax.text(x+w/2,y+h/2,text,color=INK,ha='center',va='center',fontsize=size)

def arrow(ax,start,end,dashed=False):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=15,color=LINE,
        linewidth=1.6,linestyle='--' if dashed else '-'))

def save(fig,name):
    fig.savefig(OUT/(name+'.png'),dpi=190,bbox_inches='tight',facecolor='white')
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)

fig,ax=canvas('INUDI Perú · Arquitectura de servicios','Ejecución en una PC. La atención de matrículas y el procesamiento Spark se operan por turnos.')
box(ax,.35,5.2,2.35,1.05,'Navegador\n127.0.0.1:8010',SAND)
box(ax,3.4,5.2,3.65,1.05,'Entrada y Service NodePort\nK3s/k3d · nodo único')
box(ax,8,5.2,4.1,1.05,'PostgreSQL · Compose\nRed interna · sin puerto público',GREEN)
box(ax,3.4,3.5,1.65,1.05,'API / web\nRéplica 1',GREEN)
box(ax,5.4,3.5,1.65,1.05,'API / web\nRéplica 2',GREEN)
arrow(ax,(2.78,5.73),(3.3,5.73));arrow(ax,(4.23,5.12),(4.23,4.63));arrow(ax,(6.22,5.12),(6.22,4.63))
ax.plot([4.6,4.6,7.45,7.45],[4.63,4.88,4.88,5.75],color=LINE,linewidth=1.6)
arrow(ax,(7.45,5.75),(7.92,5.75))
ax.plot([7.14,7.7,7.7],[4.05,4.05,5.35],color=LINE,linewidth=1.6)
arrow(ax,(7.7,5.35),(7.92,5.35))
box(ax,.35,1.45,2.65,1.05,'Grafana\n127.0.0.1:3010',SAND)
box(ax,3.6,1.45,3.45,1.05,'Prometheus + Blackbox\nMétricas y sonda HTTP')
arrow(ax,(3.52,1.97),(3.08,1.97));arrow(ax,(4.23,3.42),(4.23,2.58),True);arrow(ax,(6.22,3.42),(6.22,2.58),True)
box(ax,8,1.45,4.1,1.05,'Spark · Master + 2 Workers\nDriver y disco de trabajo compartido',GREEN)
arrow(ax,(10.05,5.12),(10.05,2.58),True)
ax.text(10.38,3.84,'Corte CSV\ny resumen\nvalidado',ha='left',va='center',color=INK,fontsize=10)
ax.text(.35,.55,'Línea continua: acceso del modo transaccional. Línea discontinua: recolección o intercambio por corte.',color='#526579',fontsize=10)
ax.text(.35,.17,'Las dos réplicas y los dos Workers comparten el mismo equipo físico.',color='#526579',fontsize=10)
save(fig,'arquitectura-servicios')

fig,ax=canvas('INUDI Perú · Modelo de información','Unicidad del correo y de la matrícula respaldada por restricciones en PostgreSQL.')
box(ax,.4,3.05,3.45,2.65,'ALUMNOS\n\nid · clave primaria\nnombres / apellidos\nemail · UNIQUE normalizado\nfecha_registro / activo',GREEN)
box(ax,4.8,2.75,3.45,3.25,'MATRÍCULAS\n\nid · clave primaria\nalumno_id · clave foránea\ncurso_id · clave foránea\nfecha / estado\nUNIQUE (alumno_id, curso_id)',BLUE)
box(ax,9.2,3.05,3.35,2.65,'CURSOS\n\nid · clave primaria\ncodigo / nombre\ndescripcion / activo',GREEN)
arrow(ax,(3.93,4.35),(4.72,4.35));arrow(ax,(9.12,4.35),(8.33,4.35))
ax.text(4.33,4.65,'1 : N',ha='center',color=INK);ax.text(8.74,4.65,'1 : N',ha='center',color=INK)
box(ax,2,1.05,9.05,.85,'ANÁLISIS DE EJECUCIONES · referencia, fecha de corte, resumen y entradas',SAND,size=10)
ax.text(.4,.38,'El reporte conserva el corte analizado; nuevas matrículas no actualizan ese corte automáticamente.',color='#526579',fontsize=10)
save(fig,'modelo-informacion')

fig,ax=canvas('INUDI Perú · Flujo de análisis de actividad','Dos fuentes diferenciadas, resultados contrastados y publicación exclusiva del corte operativo.')
box(ax,.45,4.85,3.15,1.1,'Corte operativo\nMatrículas y actividad\nregistrada',GREEN)
box(ax,.45,2.7,3.15,1.1,'Escenario generado\n100 000 matrículas\n200 000 solicitudes',SAND)
box(ax,4.5,3.75,3.25,1.6,'Spark Standalone\nMaster + 2 Workers\n8 particiones por entrada\nCaché en memoria')
arrow(ax,(3.68,5.4),(4.42,4.82));arrow(ax,(3.68,3.25),(4.42,4.13))
box(ax,8.7,3.75,3.45,1.6,'Validación independiente\nTotales y agrupaciones\ncomparados con Python',GREEN)
arrow(ax,(7.83,4.55),(8.62,4.55))
box(ax,8.7,1.2,3.45,1.15,'PostgreSQL → Reportes\nSolo resultados operativos',GREEN)
arrow(ax,(10.4,3.67),(10.4,2.43))
box(ax,.45,.85,6.95,1.25,'Evidencia conservada\nCSV, referencias, JSON, eventos, DAG, planes y registros',BLUE)
arrow(ax,(6.12,3.67),(6.12,2.18),True)
ax.text(.45,.2,'El escenario generado no se importa a la base transaccional ni se presenta como actividad de clientes.',color='#526579',fontsize=10)
save(fig,'flujo-analitico')
print(OUT)

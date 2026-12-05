"""Graficos reproducibles de red bayesiana y matriz de confusion."""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from knowledge import CAUSES,SYMPTOMS,REL
ROOT=Path(__file__).parent
OUT=ROOT/'outputs'
M=json.loads((OUT/'metricas.json').read_text())
# Diagrama de modelo causal simplificado para no saturar a 17 sintomas.
fig,ax=plt.subplots(figsize=(10,5.7),dpi=170)
fig.patch.set_facecolor('white');ax.axis('off');ax.set_xlim(0,10);ax.set_ylim(0,6)
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
causes=[('C1 Malware',.55,4.55),('C2 RAM',2.35,4.55),('C3 Disco',4.15,4.55),('C4 Temperatura',5.95,4.55),('C9 Red',7.95,4.55)]
symptoms=[('S15 Alertas',.6,1.10),('S4 Pantalla azul',2.55,1.10),('S8 Ruido disco',4.5,1.10),('S11 Ventilador',6.5,1.10),('S7 Internet',8.45,1.10)]
for name,x,y in causes:
 ax.add_patch(FancyBboxPatch((x,y),1.4,.63,boxstyle='round,pad=.09,rounding_size=.14',fc='#e7f2f4',ec='#307680',lw=1.6));ax.text(x+.7,y+.32,name,ha='center',va='center',fontsize=9,color='#153b43',fontweight='bold')
for name,x,y in symptoms:
 ax.add_patch(FancyBboxPatch((x,y),1.35,.65,boxstyle='round,pad=.09,rounding_size=.14',fc='#eff0fb',ec='#5d69a3',lw=1.6));ax.text(x+.68,y+.32,name,ha='center',va='center',fontsize=8.7,color='#28325c')
for (a,b) in [(0,0),(1,1),(2,2),(3,3),(4,4)]:
 cx=causes[a][1]+.7;tx=symptoms[b][1]+.66
 ax.add_patch(FancyArrowPatch((cx,4.46),(tx,1.88),arrowstyle='-|>',mutation_scale=15,color='#7990a7',lw=1.7))
ax.text(5,5.65,'Red bayesiana de diagnostico: fragmento representativo',ha='center',fontsize=15,color='#152c47',fontweight='bold')
ax.text(5,3.12,'Modelo completo: C (10 estados) → S1, S2, ..., S17 (binarios)',ha='center',fontsize=13,fontweight='bold',color='#32557a',bbox={'facecolor':'white','edgecolor':'#dae2ec','boxstyle':'round,pad=.5'})
ax.text(5,.48,'Las flechas son dependencias probabilisticas; un sintoma puede aparecer con varias causas.',ha='center',fontsize=10,color='#5b6673')
fig.savefig(OUT/'fig_red_bayesiana_modelo.png',bbox_inches='tight');plt.close(fig)
# confusion
arr=np.array(M['confusion']);fig,ax=plt.subplots(figsize=(8.2,7.1),dpi=170)
im=ax.imshow(arr,cmap='Blues',vmin=0,vmax=3)
ax.set_xticks(range(10),M['labels'],rotation=45,ha='right',fontsize=10);ax.set_yticks(range(10),M['labels'],fontsize=10)
ax.set_xlabel('Prediccion del prototipo',fontsize=12);ax.set_ylabel('Causa esperada del escenario',fontsize=12)
for i in range(10):
 for j in range(10):
  ax.text(j,i,str(arr[i,j]),ha='center',va='center',color='white' if arr[i,j]>1 else '#2f4053',fontsize=10)
ax.set_title('Matriz de confusion: 30 escenarios academicos\n28/30 aciertos top-1',fontsize=13,pad=13)
fig.colorbar(im,ax=ax,fraction=.035,pad=.03).set_label('Numero de casos')
fig.tight_layout();fig.savefig(OUT/'fig_matriz_confusion.png',bbox_inches='tight');plt.close(fig)
# bars per class distribution and categories
fig,ax=plt.subplots(figsize=(8.5,3.0),dpi=170)
ax.bar(list(M['labels']),[3]*10,color='#628ab6')
ax.set_title('Evaluacion: tres escenarios por cada causa (n=30)',fontsize=13)
ax.set_ylabel('Casos de prueba');ax.set_ylim(0,3.7);ax.grid(axis='y',alpha=.15)
fig.tight_layout();fig.savefig(OUT/'fig_distribucion_casos.png',bbox_inches='tight');plt.close(fig)

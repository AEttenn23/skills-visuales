#!/usr/bin/env python3
"""Lamina de medidas -> out/<nombre>_esquema.png. Ficha: muros.X.piezas=[[desde,hasta,"nombre"]..] en modulos desde la entrada; "nota_escala" """
from comun import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle
u=ESC;LEN=NM*PASO*u;H=TT*u;A2=WU*u/2;RO='#c0392b';T=dict(color='#222');es=lambda v:f'{v:.2f}'.replace('.',',');nm=dict(L='izq',R='dcho')
fig=plt.figure(figsize=(26,16),facecolor='#f4f3ef');fig.text(.03,.955,CFG.get('titulo',CFG['nombre']).upper()+' · ESQUEMA 1:1',fontsize=30,weight='bold',**T);fig.text(.03,.93,'Medidas en metros. '+CFG.get('nota_escala',''),fontsize=15,**T)
for i,s in enumerate(LADOS):
    ax=fig.add_axes([.03,.69-.235*i,.94,.225]);im=np.hstack([cv2.imread(f'out/tex/muro_{nm[s]}_{j}.jpg') for j in (1,2)]);ax.imshow(cv2.cvtColor(cv2.resize(im,(8192,int(NH*8192/FULL)),interpolation=3),4),extent=[0,LEN,0,H]);ax.set_xlim(-.2,LEN+.2);ax.set_ylim(-.75,H+.5);ax.axis('off');ax.text(0,H+.2,f"Muro {'izquierdo' if s=='L' else 'derecho'} (de frente, desplegado)",fontsize=17,weight='bold',**T)
    for j in range(NM+1):
        x=j*LEN/NM;ax.plot([x,x],[-.12,0],color='#222',lw=1)
        if j<NM: ax.text(x+LEN/NM/2,-.3,f'M{j+1 if s=="L" else NM-j}',ha='center',fontsize=11,**T)
    a,b=('ENTRADA','FONDO') if s=='L' else ('FONDO','ENTRADA');ax.text(0,-.62,a,fontsize=12,weight='bold',color=RO);ax.text(LEN,-.62,b,ha='right',fontsize=12,weight='bold',color=RO)
ax=fig.add_axes([.03,.03,.33,.40]);pr=[(A2-a*u,(h-ZS)*u) for a,h in PROF];zt=pr[-1][1];ax.add_patch(Polygon(pr+[(-x,z) for x,z in pr[::-1]],fc='#dedbd2',ec='#222',lw=2));ax.text(-A2-.7,zt+.35,'Sección',fontsize=17,weight='bold',**T)
def dim(a,b,t,dx=0,dy=0,r=0): ax.annotate('',b,a,arrowprops=dict(arrowstyle='<->',color=RO,lw=1.6));ax.text((a[0]+b[0])/2+dx,(a[1]+b[1])/2+dy,t,ha='center',va='center',fontsize=14,color=RO,rotation=r)
dim((-A2,zt/2),(A2,zt/2),es(2*A2),0,.12);dim((A2*.5,0),(A2*.5,zt),es(zt),.14,zt*.2,90)
for a,b in zip(pr,pr[1:]): dim((-A2-.3,a[1]),(-A2-.3,b[1]),es(b[1]-a[1]),-.26)
ax.set_xlim(-A2-.9,A2+.4);ax.set_ylim(-.3,zt+.6);ax.set_aspect('equal');ax.axis('off')
ax=fig.add_axes([.40,.05,.57,.36]);ax.text(0,A2+2.4,'Planta y orden de las piezas',fontsize=17,weight='bold',**T);P=LEN/NM
for s,y,g in (('L',A2,1),('R',-A2,-1)):
    ax.add_patch(Rectangle((0,y if g>0 else y-.25),LEN,.25,fc='#b9b6ac',ec='#222'))
    for i,(a,b,t) in enumerate(CFG['muros'].get(s,{}).get('piezas',[])): ax.add_patch(Rectangle((a*P+.05,y+(.25 if g>0 else -.47)),(b-a)*P-.1,.22,fc=RO if i%2 else '#2c3e50'));ax.text((a+b)/2*P,y+g*.6,t.replace('|','\n'),ha='center',va='bottom' if g>0 else 'top',fontsize=11.5,**T)
for j in range(NM+1): ax.plot([j*P]*2,[-A2,A2],color='#999',lw=.7)
ax.annotate('',(LEN*.13,0),(.5,0),arrowprops=dict(arrowstyle='-|>',color=RO,lw=3));ax.text(LEN*.14,0,'entrada',va='center',fontsize=14,**T);y=-A2-2;ax.annotate('',(LEN,y),(0,y),arrowprops=dict(arrowstyle='<->',color=RO,lw=1.6));ax.text(LEN/2,y-.45,f"{es(LEN)} m = {NM} módulos de {es(P)} m",ha='center',fontsize=14,color=RO);ax.set_xlim(-.5,LEN+.5);ax.set_ylim(y-1,A2+3);ax.set_aspect('equal');ax.axis('off');fig.savefig(f"out/{CFG['nombre']}_esquema.png",dpi=130,facecolor=fig.get_facecolor())

#!/usr/bin/env python3
"""Dentro de la carpeta: ajusta planos a cada modelo SfM y saca cada pared vista de frente -> planos.json, s/planos.jpg"""
import json
from comun import *
rng=np.random.default_rng(0)
def ransac(P,th,n=1500):
    bc=-1
    for _ in range(n):
        a,b,c=P[rng.choice(len(P),3,False)];v=np.cross(b-a,c-a);l=np.linalg.norm(v)
        if l<1e-9: continue
        v/=l;k=np.abs((P-a)@v)<th
        if k.sum()>bc: bc=k.sum();best=k
    for _ in range(3): c=P[best].mean(0);v=np.linalg.svd(P[best]-c,full_matrices=False)[2][2];best=np.abs((P-c)@v)<th
    return v,c,best
out={}
for m in SF['modelos']:
    k=m['k'];P,cs=cams(k)
    if len(P)<300: print('modelo',k,'descartado: pocos puntos');continue
    C=np.array([-R.T@t for f,R,t in cs]); up=-np.array([R[1] for f,R,t in cs]).mean(0);up/=np.linalg.norm(up); med=np.median(np.linalg.norm(P-C.mean(0),axis=1)); rest=P;pl=[]
    for j in range(4):
        if len(rest)<max(150,.03*len(P)): break
        v,c,b=ransac(rest,med*.012);d=np.median((C-c)@v)
        if d<0: v,d=-v,-d
        par=[round(float(np.array(q['n'])@v),2) for q in pl]
        # un "plano" paralelo a otro ya hallado y pegado a el es ruido, no una pared
        ruido=any(p>.97 and abs((c-np.array(q['c']))@np.array(q['n']))<.15*q['d'] for p,q in zip(par,pl))
        if not ruido:
            pl.append(dict(n=v.tolist(),c=c.tolist(),inl=int(b.sum()),d=float(d),tipo='pared' if abs(v@up)<.5 else 'suelo/techo')); print(f"modelo {k} [{m['desde']}-{m['hasta']}] plano {len(pl)-1}: {pl[-1]['tipo']}, {b.sum()} puntos, dist {d:.2f}, coseno con anteriores {par}")
        rest=rest[np.abs((rest-c)@v)>med*.03]
    out[str(k)]=dict(up=up.tolist(),planes=pl)
json.dump(out,open('planos.json','w')); PL.update(out); ims=[]
for k in out:
    for i,q in enumerate(out[k]['planes']):
        if q['tipo']!='pared': continue
        X,Y,n,O,d=plano(k,i);e=extent(int(k),i);st=d/60; u=np.arange(e[0,0]-.6*d,e[1,0]+.6*d,st);v=np.arange(e[1,1]+.7*d,e[0,1]-.7*d,-st)
        if len(u)*len(v)>2e7: continue
        b=np.zeros((len(v),len(u)),np.float32);o=np.zeros((len(v),len(u),3),np.uint8); frontal(int(k),i,u,v,O,X,Y,b,o); o=aclara(o); cv2.imwrite(f's/pared_{k}_{i}.jpg',o); ims.append((f'{k}_{i}',o))
hoja('s/planos.jpg',ims,2,1000); print('mira s/planos.jpg y rellena "muros" en proyecto.json')

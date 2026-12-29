#!/usr/bin/env python3
"""Mosaico entero de cada muro con regla, para leer juntas y aristas.
 s/medir_L*.jpg: regla en px (60 px/unidad) -> anota las juntas verticales y el borde del zocalo ("base")
 s/perfil_L.jpg (si ya hay "base" en la ficha): lineas horizontales por tramo, desplazamiento respecto a base
 s/boca_*.jpg (si hay "ref"): seccion de la boca de frente, en unidades"""
from comun import *
W=cadena(); geo={}
def mosaico(s,W1,ext):
    u=np.arange(ext[0],ext[1],1/PXU);v=np.arange(ext[3],ext[2],-1/PXU);b=np.zeros((len(v),len(u)),np.float32);o=np.zeros((len(v),len(u),3),np.uint8)
    for k,pi,M in W1:
        X,Y,n,O,d=plano(k,pi);J=np.linalg.inv(M);frontal(k,pi,u,v,O+J[0,2]*X+J[1,2]*Y,J[0,0]*X+J[1,0]*Y,J[0,1]*X+J[1,1]*Y,b,o,np.hypot(*M[:2,0]),2)
    return aclara(o),u,v
for s in LADOS:
    E=[]
    for k,pi,M in W[s]: e=extent(k,pi);c=np.array([[x,y,1] for x in e[:,0] for y in e[:,1]])@M.T;E.append((c[:,:2].min(0),c[:,:2].max(0)))
    E=np.array(E);ext=(E[:,0,0].min()-1.5,E[:,1,0].max()+1.5,E[:,0,1].min()-2,E[:,1,1].max()+2); o,u,v=mosaico(s,W[s],ext); cv2.imwrite(f's/mosaico_{s}.png',o)
    base=CFG['muros'][s].get('base'); bl=np.interp(np.arange(len(u)),*np.array(base,float).T) if base else None; geo[s]=dict(u=u,v=v,base=bl)
    g=cv2.cvtColor(o,6).astype(np.float32);q=g-cv2.GaussianBlur(g,(0,0),30);sd=np.sqrt(cv2.GaussianBlur(q*q,(0,0),30))+2;z=cv2.cvtColor(np.clip(120+45*q/sd,0,255).astype(np.uint8),8);H,WW=z.shape[:2];n=max(1,round(WW/700));w=WW//n
    for x in range(0,WW,60):
        cv2.line(z,(x,0),(x,H if x%300==0 else 6),(0,90,90) if x%300==0 else (0,255,255),1)
        if x%300==0: cv2.putText(z,str(x),(x+2,18),0,.5,(0,255,255),1)
    for y in range(0,H,60):
        z[y,::12]=(0,200,0)
        for x0 in range(0,WW,w): cv2.putText(z,str(y),(x0+1,y+4),0,.4,(0,255,0),1)
    a=[cv2.resize(z[:,i*w:(i+1)*w],None,fx=2,fy=2,interpolation=2) for i in range(n)]
    for i in range(0,n,2): cv2.imwrite(f's/medir_{s}{i//2+1}.jpg',np.vstack(a[i:i+2]))
    print(s,'mosaico',o.shape,'| laminas de',w,'px de ancho a 2x')
    if base:
        T=[]
        for j,t in enumerate(W[s]):
            oo,_,_=mosaico(s,[t],ext);yy=np.arange(-260,90)[:,None]+bl[None];xx=np.repeat(np.arange(len(u))[None],350,0);r=cv2.cvtColor(cv2.remap(oo,np.float32(xx),np.float32(yy),1),6).astype(np.float32);r=cv2.GaussianBlur(r,(0,0),sigmaX=8,sigmaY=.8);r=np.clip(128+14*(r-cv2.GaussianBlur(r,(0,0),sigmaX=8,sigmaY=14)),0,255).astype(np.uint8);r=cv2.cvtColor(cv2.resize(r,(len(u)//2,700)),8)
            for x in range(0,len(u),100): cv2.putText(r,str(x),(x//2,10),0,.35,(0,255,255),1)
            c0,c1=[int((E[j,q,0]+(-1,1)[q]-u[0])*30) for q in (0,1)]
            for y in range(-240,90,20): cv2.putText(r,str(y),(max(0,c0)+2,(y+260)*2+4),0,.35,(0,255,0),1)
            T.append((f'k{t[0]}',r[:,max(0,c0):c1]))
        hoja(f's/perfil_{s}.jpg',T,2,1100)
pickle.dump(geo,open('geo.pkl','wb'))
if 'ref' in CFG:   # {"k":5,"portal_px":{"R":2640,"L":190},"pendiente":0.062}
    rf=CFG['ref'];sl=rf.get('pendiente',0);pp=rf['portal_px'];rd={s:next(t for t in tramos(s) if t[0]==rf['k']) for s in LADOS if s in pp};s=list(rd)[0] if len(rd)==1 else 'R'
    X,Y,n,O,_=plano(*rd[s]);ax=X+sl*Y if s=='L' else -(X-sl*Y)
    if len(rd)==2: XL,YL,nl,OL,_=plano(*rd['L']);lat=n-nl;lat/=np.linalg.norm(lat);wid=float((OL-O)@lat)
    else: lat=n if s=='R' else -n;wid=None
    ax=ax-lat*(ax@lat);ax/=np.linalg.norm(ax);up=np.cross(ax,lat);up=up if up@Y>0 else -up; g=geo[s]['u'];s0=float((X*(g[0]+pp[s]/PXU))@ax)
    if s=='L' : lat=lat
    Or=O if s=='R' else O-lat*(wid or 0); pickle.dump(dict(ax=ax,lat=lat,up=up,Or=Or,s0=s0,rd=rd),open('ref.pkl','wb')); print('ancho entre muros (u):',wid)
    cs=cams(rf['k'])[1];S1=130;uu=np.arange(-1.2,(wid or 4)+1.9,1/S1);vv=np.arange(3.2,-3,-1/S1);T=[]
    fr=[f for f,R,t in cs if (-R.T@t-Or)@ax<s0-.3 and (R[2]@ax)>.8]
    for f0 in fr[::max(1,len(fr)//4)][:4]:
        f,R,t=next(c for c in cs if c[0]==f0);x,y,z=proj(R,t,Or+ax*s0,-lat,up,-uu[::-1],vv);im=aclara(cv2.remap(lin(f),np.nan_to_num(x,nan=-9),np.nan_to_num(y,nan=-9),1),.5)
        for k in range(-1,int(uu[-1])+1): px=int((uu[-1]-k)*S1);cv2.line(im,(px,0),(px,10),(0,255,255),2);cv2.putText(im,str(k),(px+2,24),0,.6,(0,255,255),2)
        for k in range(-3,4): py=int((3.2-k)*S1);cv2.line(im,(0,py),(12,py),(0,255,0),2);cv2.putText(im,str(k),(14,py+4),0,.6,(0,255,0),2)
        T.append((f'boca {f}',im))
    if T: hoja('s/boca.jpg',T,2,880);print('mira s/boca.jpg: lee el perfil del muro derecho (lat desde el muro, altura) de suelo a techo')
    else: print('ningun fotograma mira a la boca desde fuera: mide el perfil con las lineas de s/perfil_*.jpg')

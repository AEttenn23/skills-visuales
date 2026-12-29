"""Nucleo comun. Se ejecuta DENTRO de la carpeta de trabajo; lee sfm.json, planos.json y proyecto.json (la ficha)."""
import json,os,pickle,sys
import cv2,numpy as np
cv2.setNumThreads(os.cpu_count() or 2)
SF=json.load(open('sfm.json')); F,K1,W0,H0=SF['focal'],SF['k1'],SF['W'],SF['H']; CX,CY=W0/2,H0/2; E0=max(W0,H0)/1920
sh=json.load(open('sharp.json')); I3=np.eye(3)
PL=json.load(open('planos.json')) if os.path.exists('planos.json') else {}
CFG=json.load(open('proyecto.json')) if os.path.exists('proyecto.json') else {}
LADOS=[s for s in 'LR' if s in CFG.get('muros',{})]; SG=dict(L=1,R=-1)
_ic,_mc={},{}
def lin(k):
    if k not in _ic:
        _ic[k]=cv2.imread('all/%04d.jpg'%k)
        if len(_ic)>30: _ic.pop(next(iter(_ic)))
    return _ic[k]
def cams(k):
    if k not in _mc:
        import pycolmap as p
        m=p.Reconstruction(f"{CFG.get('modelos','sfm')}/{k}"); r=[]
        for i in sorted(m.images.values(),key=lambda i:i.name):
            T=i.cam_from_world(); r.append((int(i.name[:-4]),T.rotation.matrix(),np.array(T.translation)))
        P=np.array([q.xyz for q in m.points3D.values() if q.track.length()>=3 and q.error<2.5]); _mc[k]=(P,r)
    return _mc[k]
def plano(k,pi):
    pl=PL[str(k)]['planes'][pi]; n=np.array(pl['n']); up=np.array(PL[str(k)]['up']); up=up-n*(up@n); up/=np.linalg.norm(up); return np.cross(up,n),up,n,np.array(pl['c']),pl['d']
def extent(k,pi):
    X,Y,n,O,d=plano(k,pi); P,_=cams(k); P=P[np.abs((P-O)@n)<.05*d]; return np.percentile(np.c_[(P-O)@X,(P-O)@Y],[.4,99.6],axis=0)
def proj(R,t,O,X,Y,u,v):
    a=R@X;b=R@Y;c=R@O+t; q=[(c[i]+a[i]*u[None,:]+b[i]*v[:,None]).astype(np.float32) for i in range(3)]
    z=np.where(q[2]>.05,q[2],np.nan);x=q[0]/z;y=q[1]/z;r2=x*x+y*y;r2=np.where(r2>6,np.nan,r2);d=1+K1*r2; return F*x*d+CX,F*y*d+CY,q[2]
def dentro(x,y,m): return (x>m)&(x<W0-m)&(y>m)&(y<H0-m)
def frontal(k,pi,u,v,O2,X2,Y2,best,out,sc=1.,paso=1,esc=.5):
    """vista de frente: en cada pixel gana la mejor camara"""
    X,Y,n,O,d=plano(k,pi)
    for f,R,t in cams(k)[1][::paso]:
        hh=(-R.T@t-O)@n
        if hh<.1*d: continue
        x,y,z=proj(R,t,O2,X2,Y2,u,v); r=np.hypot(x-CX,y-CY)/E0
        w=np.nan_to_num(np.where(dentro(x,y,4)&(z>0),np.exp(-(r/700)**2)*hh/z**3/sc**2*sh[f-1][0]**.5,0)).astype(np.float32); Q=w>best
        if Q.sum()<100: continue
        src=lin(f) if esc==1 else cv2.resize(lin(f),None,fx=esc,fy=esc,interpolation=3);im=cv2.remap(src,np.nan_to_num(x*esc,nan=-9),np.nan_to_num(y*esc,nan=-9),1); out[Q]=im[Q];best[Q]=w[Q]
aclara=lambda o,g=.55:(255*(o/255.)**g).astype(np.uint8)
def hoja(fn,ims,n,W):
    T=[]
    for name,i in ims:
        i=cv2.imread(i) if isinstance(i,str) else i
        i=cv2.resize(i,(W,max(1,int(i.shape[0]*W/i.shape[1]))),interpolation=3 if i.shape[1]>W else 1); cv2.putText(i,str(name),(5,i.shape[0]-8),0,.6,(0,255,255),2); T.append(i)
    rows=[]
    for a in range(0,len(T),n):
        r=T[a:a+n];h=max(x.shape[0] for x in r); r=[cv2.copyMakeBorder(x,0,h-x.shape[0],0,4,0) for x in r]; r+=[np.zeros((h,W+4,3),np.uint8)]*(n-len(r)); rows.append(np.hstack(r))
    cv2.imwrite(fn,np.vstack(rows))
def tramos(s): return [(t['k'],t['pi']) for t in CFG['muros'][s]['tramos']]
def cadena():
    """matrices de cada tramo al sistema del primer tramo de su muro"""
    R=pickle.load(open('empalmes.pkl','rb')); W={}
    for s in LADOS:
        t=tramos(s); M=I3; W[s]=[(*t[0],M)]
        for a,b in zip(t,t[1:]): M=M@R[(a,b)]['M']; W[s].append((*b,M))
    return W
PXU=60   # px por unidad en el mosaico de medir
# ---- geometria final (tras 5_ajuste) ----
if 'seccion' in CFG:
    PROF=CFG['seccion']['perfil']; WU=CFG['seccion']['ancho_u']; PASO=CFG['seccion']['paso_u']; NM=CFG['seccion']['n_modulos']; ZS=PROF[0][1]
    SEG=[float(np.hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(PROF,PROF[1:])]; TT=sum(SEG); ESC=CFG['escala_m_por_u']
    FULL=CFG.get('tex_ancho',16384); PM=FULL/NM; S=PM/PASO; NH=int(round(TT*S))
def paneles():
    r=[];t=0
    for (d0,h0),(d1,h1),L in zip(PROF,PROF[1:],SEG): dd,dh=(d1-d0)/L,(h1-h0)/L; r.append((t,L,d0,h0,dd,dh,(dh,-dd))); t+=L
    return r
class Mod:
    def __init__(s,lado,k,pi):
        MF=pickle.load(open('ajuste.pkl','rb')); M=MF[(k,pi)]; s.side=lado;s.k=k; s.X,s.Y,s.n,s.O,_=plano(k,pi); s.Mi=np.linalg.inv(M); s.sc=1/np.hypot(*M[:2,0]); s.sg=SG[lado]; s.cs=cams(k)[1]
    def p0(s,S_,d,h): q=s.Mi@np.array([s.sg*S_,h,1.]); return s.O+s.X*q[0]+s.Y*q[1]+s.n*d*s.sc
    def basis(s): z=s.p0(0,0,0); return z,s.p0(1,0,0)-z,s.p0(0,1,0)-z,s.p0(0,0,1)-z
def motion(cs,O,n,sc):
    """px/fotograma de desplazamiento sobre el muro = desenfoque probable"""
    out={}
    for i,(f,R,t) in enumerate(cs):
        C=-R.T@t;best=[]
        for j in (i-1,i+1):
            if 0<=j<len(cs):
                f2,R2,t2=cs[j];e=[]
                for px in ((.5,.5),(.28,.31),(.72,.68)):
                    x,y=px[0]*W0,px[1]*H0; ray=R.T@np.array([(x-CX)/F,(y-CY)/F,1]); den=ray@n; lam=((O-C)@n)/den if abs(den)>1e-6 else 3; lam=lam if 0<lam<20*sc else 5*sc
                    q=R2@(C+lam*ray)+t2; e.append(np.hypot(F*q[0]/q[2]+CX-x,F*q[1]/q[2]+CY-y)/abs(f2-f) if q[2]>0 else 200)
                best.append(np.median(e))
        out[f]=float(np.mean(best))/E0
    return out

#!/usr/bin/env python3
"""Ajuste global: juntas (rejilla regular), aristas, empalmes y boca a la vez -> ajuste.pkl. Despues superpone la malla en fotogramas reales (s/malla.jpg).
Ficha: muros.X.tramos[i].juntas=[[indice,px]..]; muros.X.tramos[i].lineas=[[px,desfase,tipo]..]
 tipo: l=arista zocalo/muro  w=arista muro/chaflan (reales) | c=chaflan/techo  f=zocalo/suelo (se ven con paralaje; se corrige)"""
from comun import *
W=cadena();geo=pickle.load(open('geo.pkl','rb'));G=pickle.load(open('ref.pkl','rb'));EM=pickle.load(open('empalmes.pkl','rb'))
idx={}
for s in LADOS:
    for k,pi,_ in W[s]: idx[(k,pi)]=4*len(idx)
N=4*len(idx);PF=PROF
def solve(CAM,ver):
    A,B,tag=[],[],[]
    def add(r,b,w,t): A.append(r*w);B.append(b*w);tag.append((t,w))
    def fila(key,uv,c,r=None,sn=1):
        r=np.zeros(N) if r is None else r;i=idx[key];u,v=uv
        if c==0: r[i]+=sn*u;r[i+1]-=sn*v;r[i+2]+=sn
        else: r[i+1]+=sn*u;r[i]+=sn*v;r[i+3]+=sn
        return r
    for s in LADOS:
        g=geo[s]
        for t,(k,pi,M) in zip(CFG['muros'][s]['tramos'],W[s]):
            loc=lambda x,y:(np.linalg.inv(M)@[g['u'][0]+x/PXU,g['v'][0]-y/PXU,1])[:2]; by=lambda x:np.interp(x,np.arange(len(g['base'])),g['base']); D,ch=CAM.get((k,pi),(1.8,.05))
            for j,x in t.get('juntas',[]): add(fila((k,pi),loc(x,by(x)-150),0),SG[s]*j*PASO,1,f'junta {s}{j}')
            par=lambda p:ch+(p[1]-ch)*D/max(D-p[0],.3)
            for x,off,c in t.get('lineas',[]):
                if c=='l': h,w=PF[1][1],2
                elif c=='w': h,w=PF[-2][1],2
                elif c=='c': h,w=par(PF[-1]),2
                else: h,w=par(PF[0]),1.2
                add(fila((k,pi),loc(x,by(x)+off),1),h,w,f'linea {s}{c}@{x}')
    for s,key in G['rd'].items():
        X,Y,n,O,_=plano(*key)
        for u in (-3,3):
            for v in (-1,1): add(fila(key,(u,v),0),((O+X*u+Y*v-G['Or'])@G['ax']-G['s0'])*SG[s],1,'ref')
        for hh in (PF[0][1],PF[-1][1]): q=G['Or']+G['ax']*G['s0']+G['up']*hh-O;add(fila(key,(q@X,q@Y),1),hh,3,'ref')
    for (a,b),e in EM.items():
        w=1.2/np.sqrt(max(1,len(e['pa'])/8))
        for p,q in zip(e['pa'],e['pb']):
            for c in (0,1): r=fila(a,p,c);fila(b,q,c,r,-1);add(r,0,w,f'empalme {a[0]}-{b[0]}')
    A_,B_=np.array(A),np.array(B);w=np.ones(len(B_))
    for _ in range(15): x=np.linalg.lstsq(A_*w[:,None],B_*w,rcond=None)[0];r=A_@x-B_;w=1/np.sqrt(1+(r/.12)**2)
    if ver:
        e=[(t,abs(v)/q*ESC*100) for (t,q),v in zip(tag,r)]
        for g_ in sorted({t.split()[0]+(' '+t.split()[1] if t.startswith('emp') else '') for t,_ in e}): z=[v for t,v in e if t.startswith(g_)];print(f'{g_}: error p50 {np.median(z):.1f} cm, max {max(z):.1f} cm')
        for t,v in e:
            if v>15 and not t.startswith('emp'): print('  revisar',t,f'{v:.0f} cm')
        for k,i in idx.items(): print('  tramo',k,'escala',np.hypot(x[i],x[i+1]).round(3),'giro',np.degrees(np.arctan2(x[i+1],x[i])).round(2))
    return {k:np.array([[x[i],-x[i+1],x[i+2]],[x[i+1],x[i],x[i+3]],[0,0,1]]) for k,i in idx.items()}
CAM={}
for it in range(5):
    M=solve(CAM,it==4)
    for k,mm in M.items():
        X,Y,n,O,_=plano(*k);C=np.array([-R.T@t for f,R,t in cams(k[0])[1] if (R[2]@-n)>.7])
        if len(C): C=C-O;q=np.c_[C@X,C@Y,np.ones(len(C))]@mm.T;CAM[k]=(float(np.median(C@n)*np.hypot(*mm[:2,0])),float(np.median(q[:,1])))
pickle.dump(M,open('ajuste.pkl','wb'))
print('altura del movil sobre el suelo (m):',{k[0]:round((c[1]-ZS)*ESC,2) for k,c in CAM.items()},'<- 1,4-1,7 es lo normal; si no, la escala esta mal')
def malla(s,k,pi,f0):
    m=Mod(s,k,pi);f,R,t=min(m.cs,key=lambda c:abs(c[0]-f0));im=aclara(lin(f)); pr=[tuple(p) for p in PROF]+([(WU-d,h) for d,h in PROF[::-1]]+[tuple(PROF[0])] if WU else [])
    def line(a,b,c):
        P=[R@m.p0(*(np.array(a)+(np.array(b)-a)*x))+t for x in np.linspace(0,1,40)];P=[None if p[2]<.15*m.sc else (int(F*p[0]/p[2]+CX),int(F*p[1]/p[2]+CY)) for p in P]
        for u,v in zip(P,P[1:]):
            if u and v and max(map(abs,u+v))<9000: cv2.line(im,u,v,c,2)
    for j in range(NM+1):
        for a,b in zip(pr,pr[1:]): line((j*PASO,*a),(j*PASO,*b),(0,255,255) if j%5 else (0,0,255))
    for a in pr: line((0,*a),(NM*PASO,*a),(255,255,0))
    return im
T=[]
for s in LADOS:
    for k,pi in tramos(s):
        q=[c[0] for c in cams(k)[1]]
        for f in (q[len(q)//6],q[len(q)//2],q[5*len(q)//6]): T.append((f'{s}{k} f{f}',malla(s,k,pi,f)))
hoja('s/malla.jpg',T,8,270);print('mira s/malla.jpg: amarillo=juntas, cian=aristas; deben caer sobre las del video')

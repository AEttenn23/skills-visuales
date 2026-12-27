# toda la camara a la vez: giro libre por fotograma, recorrido suave, puntos + rectas reales
import numpy as np,sys
sys.path.insert(0,'vid')
from lineas import busca
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as g1
T0,T1=26,113;TS=np.arange(T0,T1);N=len(TS);z=np.load('vid/pose9.npz');F={int(f):i for i,f in enumerate(z['f'])}
R=np.array([z['R'][F[t]] for t in TS]);C0=np.array([-z['R'][F[t]].T@z['t'][F[t]] for t in TS]);TH=.165;d0=np.array([0,1,-TH])/np.hypot(1,TH);QW=np.array([[1,0,0],[0,d0[1],d0[2]],[0,-d0[2],d0[1]]]);pw=np.array([0,0,-1.38]);aw=lambda X:(X-pw)@QW.T+pw;R=R@QW.T;C0=aw(C0)
C=C0.copy();C[:11]+=0
# recorrido inicial sin saltos; el giro se reajusta solo
v=C[:,1].copy();q=(TS<37);v[q]+=(v[11]-v[10])*np.clip((TS[q]-26)/11.,0,1)**1.0;C[:,1]=v;C=np.stack([g1(C[:,i],3.) for i in range(3)],1);Cref=C.copy()
o=[np.load('vid/obs5.npy')];o2=np.load('vid/obs4.npy').astype(float);o2[:,1]+=1e6;o.append(o2);PI=np.load('vid/pilar.npy',allow_pickle=True).item();o.append(np.array([(t,9e6+r_,*p) for t,p in PI['C'].items() for r_ in range(6)]+[(t,8e6+r_,*p) for t,p in PI['E'].items() for r_ in range(6)]));o=np.concatenate(o);o=o[(o[:,0]>=T0)&(o[:,0]<T1)]
u,inv,c=np.unique(o[:,1],return_inverse=True,return_counts=True);k=c[inv]>=3
# en el centro sobran puntos: se limita por fotograma
rg=np.random.default_rng(0);keep=np.ones(len(u),bool);t_=o[:,0].astype(int);md=np.zeros(len(u));np.add.at(md,inv,t_);md/=c
for a in range(T0,T1,3):
    w=np.where((md>=a)&(md<a+3)&(c>=3))[0]
    if len(w)>90:w=w[np.argsort(-c[w]-rg.random(len(w)))];keep[w[90:]]=False
keep[u>=8e6]=True
k&=keep[inv];o=o[k];u,pi=np.unique(o[:,1],return_inverse=True);ci=o[:,0].astype(int)-T0;xy=np.c_[(o[:,2]-540)/1500,(o[:,3]-960)/1500];M=len(u);print('puntos',M,'obs',len(o))
def triang(R,C):
    d=np.c_[xy,np.ones(len(xy))];d=np.einsum('nji,nj->ni',R[ci],d);d/=np.linalg.norm(d,axis=1,keepdims=True);P=np.eye(3)-d[:,:,None]*d[:,None];A=np.zeros((M,3,3));b=np.zeros((M,3));np.add.at(A,pi,P);np.add.at(b,pi,np.einsum('nij,nj->ni',P,C[ci]));A+=np.eye(3)*1e-5;m=np.zeros((M,3));np.add.at(m,pi,C[ci]+d*2.0);n=np.bincount(pi,minlength=M);b+=1e-5*m/n[:,None];return np.linalg.solve(A,b[...,None])[...,0]
X=triang(R,C)
# puntos de la fachada de ladrillo: a la izquierda del canto del pilar -> van en el plano e=1,38
Z8=np.load('vid/pose8.npz');G8={int(f):i for i,f in enumerate(Z8['f'])};fa=np.zeros(M);tot=np.zeros(M)
for a in range(len(o)):
    t=int(o[a,0])
    if t<=40:
        P=np.array([[.30,-.8,-1.38],[.30,.4,-1.38]])@Z8['R'][G8[t]].T+Z8['t'][G8[t]];p=P[:,:2]/P[:,2:]*1500+[540,960];x=np.interp(o[a,3],*(p[np.argsort(p[:,1])].T[::-1])) if True else 0
        w_=(o[a,3]-p[0,1])/(p[1,1]-p[0,1]);x=p[0,0]+w_*(p[1,0]-p[0,0]);fa[pi[a]]+=o[a,2]<x
    tot[pi[a]]+=1
FAC=(fa/tot>.9)|(u>=9e6);print('puntos de fachada',FAC.sum());SF=.004
if FAC.any():X[FAC,2]=-1.38
LN=np.load('vid/lineas.npy',allow_pickle=True).item();LO=[(n,t-T0,np.array(v[:4])) for (n,t),v in LN.items() if T0<=t<T1]
# pilar: medido y comprobado en 28-43
PI=np.load('vid/pilar.npy',allow_pickle=True).item()
LO=[q for q in LO if not(q[0]=='J' and q[1]+T0 in PI['J'])]+[('J',t-T0,np.array(p)) for t,p in PI['J'].items()]
for t,p in PI['L'].items():LO.append(('P',t-T0,np.array(p)))
nl=sorted({q[0] for q in LO});L={}
def toca(n):          # recta 3D inicial: dos puntos que mejor cruzan los planos de vision
    A=[];W=[]
    for m,i,p in LO:
        if m!=n:continue
        a=np.array([[(p[0]-540)/1500,(p[1]-960)/1500,1],[(p[2]-540)/1500,(p[3]-960)/1500,1]]);nn=np.cross(*a);nn/=np.linalg.norm(nn);nn=R[i].T@nn;A.append(np.r_[nn,-nn@C[i]])
    return np.array(A)
ini=dict(P=[[.326,-.5,-1.38],[.326,.3,-1.38]],J=[[3.24,.05,-1.32],[3.24,.8,-1.32]],S=[[.6,0,-1.35],[3.1,0,-1.32]],T=[[.70,-.6,-1.35],[.70,.6,-1.35]],A=[[3.4,-.4,-1.38],[3.24,.1,-1.38]],B=[[3.4,.8,-1.38],[3.8,.8,-1.38]])
L=np.array([ini[n] for n in nl],float);L0=L.copy();SL=dict(P=(.04,.004),J=(.06,.03),S=(.05,.02),T=(.6,.6),A=(.6,.6),B=(.8,.8))
VS=dict(P=.002,J=.03,S=.03,T=.05,A=.4,B=.4)
sig=dict(P=1.5,J=1.2,S=6.,T=3.,A=3.,B=3.)
def lres(Ri,Ci,l,p):
    a=(l-Ci)@Ri.T;n=np.cross(a[0],a[1]);n=n/np.hypot(n[0],n[1]);return np.array([(n@[(p[0]-540)/1500,(p[1]-960)/1500,1]),(n@[(p[2]-540)/1500,(p[3]-960)/1500,1])])*1500*np.sign(n[0]+1e-12)
def ev(R,C,X,L):
    Y=np.einsum('nij,nj->ni',R[ci],X[pi]-C[ci]);e=(Y[:,:2]/np.maximum(Y[:,2:],.05)-xy)*1500;e[Y[:,2]<.1]=200
    le=np.array([lres(R[i],C[i],L[nl.index(n)],p)/sig[n] for n,i,p in LO]);return e,Y,le
SA=.0035
def coste(R,C,X,L):
    e,_,le=ev(R,C,X,L);r2=(e**2).sum(1)/1.5**2;d2=C[2:]-2*C[1:-1]+C[:-2]
    return np.log1p(r2/4).sum()*4+np.log1p(le**2/9).sum()*9+(d2**2).sum()/SA**2+(((C-Cref)/SC[:,None])**2).sum()+(((X[FAC,2]+1.38)/SF)**2).sum()+sum((((L[j]-L0[j])/np.array([SL[n][0],VS[n],SL[n][1]]))**2).sum() for j,n in enumerate(nl))
SC=np.interp(TS,[26,34,46,52,86,96,112],[.04,.06,.05,.012,.012,.08,.25])
NC=6*N;NG=NC+6*len(nl);lam=1e-2;ct=coste(R,C,X,L);print('coste',ct.round())
sk=lambda v:np.stack([np.stack([v[...,0]*0,-v[...,2],v[...,1]],-1),np.stack([v[...,2],v[...,0]*0,-v[...,0]],-1),np.stack([-v[...,1],v[...,0],v[...,0]*0],-1)],-2)
for it in range(90):
    e,Y,le=ev(R,C,X,L);w=1/(1+(e**2).sum(1)/1.5**2/4)/1.5**2;w[Y[:,2]<.1]=0;iz=1/np.maximum(Y[:,2],.1);Jp=np.zeros((len(Y),2,3));Jp[:,0,0]=iz;Jp[:,1,1]=iz;Jp[:,0,2]=-Y[:,0]*iz**2;Jp[:,1,2]=-Y[:,1]*iz**2;Jp*=1500
    JX=Jp@R[ci];Jc=np.concatenate([-Jp@sk(Y),-JX],2)          # giro (izq.), centro
    Hc=np.zeros((N,6,6));gc=np.zeros((N,6));Hx=np.zeros((M,3,3));gx=np.zeros((M,3));np.add.at(Hc,ci,np.einsum('nai,n,naj->nij',Jc,w,Jc));np.add.at(gc,ci,np.einsum('nai,n,na->ni',Jc,w,e));np.add.at(Hx,pi,np.einsum('nai,n,naj->nij',JX,w,JX));np.add.at(gx,pi,np.einsum('nai,n,na->ni',JX,w,e))
    Hx[FAC,2,2]+=1/SF**2;gx[FAC,2]+=(X[FAC,2]+1.38)/SF**2
    Wc=np.einsum('nai,n,naj->nij',Jc,w,JX);H=np.zeros((NG,NG));g=np.zeros(NG)
    for i in range(N):H[6*i:6*i+6,6*i:6*i+6]+=Hc[i];g[6*i:6*i+6]+=gc[i]
    for a in range(N-2):          # aceleracion del recorrido
        for ax in range(3):
            ix=[6*a+3+ax,6*a+9+ax,6*a+15+ax];cc=np.array([1,-2,1.]);H[np.ix_(ix,ix)]+=np.outer(cc,cc)/SA**2;g[ix]+=cc*(cc@C[a:a+3,ax])/SA**2
    for i in range(N):
        for ax in range(3):H[6*i+3+ax,6*i+3+ax]+=1/SC[i]**2;g[6*i+3+ax]+=(C[i,ax]-Cref[i,ax])/SC[i]**2
    for (n,i,p),l_ in zip(LO,le):
        j=nl.index(n);J=np.zeros((2,12));h=1e-5
        for q in range(3):
            dv=np.zeros(3);dv[q]=h;J[:,q]=(lres(Ro.from_rotvec(dv).as_matrix()@R[i],C[i],L[j],p)/sig[n]-l_)/h;J[:,3+q]=(lres(R[i],C[i]+dv,L[j],p)/sig[n]-l_)/h
            for m in(0,1):l2=L[j].copy();l2[m]+=dv;J[:,6+3*m+q]=(lres(R[i],C[i],l2,p)/sig[n]-l_)/h
        ww=1/(1+l_**2/9);ix=np.r_[6*i:6*i+6,NC+6*j:NC+6*j+6];H[np.ix_(ix,ix)]+=J.T@(ww[:,None]*J);g[ix]+=J.T@(ww*l_)
    for j,n in enumerate(nl):
        for m in(0,1):
            for q in range(3):s=(SL[n][0],VS[n],SL[n][1])[q];H[NC+6*j+3*m+q,NC+6*j+3*m+q]+=1/s**2;g[NC+6*j+3*m+q]+=(L[j][m,q]-L0[j][m,q])/s**2
    ok=False
    for _ in range(8):
        Hi=np.linalg.inv(Hx+np.eye(3)*(lam*np.trace(Hx,axis1=1,axis2=2)[:,None,None]/3+1e-3));S=H.copy();S[np.arange(NG),np.arange(NG)]*=1+lam;S[np.arange(NG),np.arange(NG)]+=1e-6;gs=g.copy()
        WH=np.einsum('nij,njk->nik',Wc,Hi[pi]);tmp=np.einsum('nij,nj->ni',WH,gx[pi]);a_=np.zeros((N,6));np.add.at(a_,ci,tmp);gs[:NC]-=a_.ravel()
        for q in np.split(np.argsort(pi,kind='stable'),np.cumsum(np.bincount(pi,minlength=M))[:-1]):
            for a in q:
                for b in q:S[6*ci[a]:6*ci[a]+6,6*ci[b]:6*ci[b]+6]-=WH[a]@Wc[b].T
        d=-np.linalg.solve(S,gs);dc=d[:NC].reshape(N,6);bx=gx.copy();np.add.at(bx,pi,np.einsum('nij,ni->nj',Wc,dc[ci]));dx=-np.einsum('nij,nj->ni',Hi,bx)
        R2=Ro.from_rotvec(dc[:,:3]).as_matrix()@R;C2=C+dc[:,3:];X2=X+dx;L2=L+d[NC:].reshape(-1,2,3);c2=coste(R2,C2,X2,L2)
        if c2<ct:R,C,X,L=R2,C2,X2,L2;ok=True;lam=max(lam/4,1e-7);break
        lam*=5
    if not ok:break
    dd=ct-c2;ct=c2
    if it%8==0:print(it,round(ct),f'{lam:.0e}',flush=True)
    if dd<.02:break
e,Y,le=ev(R,C,X,L);r=np.linalg.norm(e,axis=1);print('fin',it,round(ct),'mediana px',np.median(r).round(2));print('cinta',[round(float(q),1) for q in r[u[pi]==9e6]]);print({int(t):(int((ci==i).sum()),float(np.median(r[ci==i]).round(1)) if (ci==i).any() else None) for i,t in enumerate(TS)})
for n in nl:print(n,L[nl.index(n)].round(3).tolist(),{int(i+T0):(l*sig[n]).round().astype(int).tolist() for (m,i,p),l in zip(LO,le) if m==n})
np.savez('vid/pose11.npz',f=TS,R=R,t=np.array([-a@b for a,b in zip(R,C)]),L=L,nl=nl,QW=QW,pw=pw);R=R@QW;C=(C-pw)@QW+pw;np.savez('vid/pose10.npz',f=TS,R=R,t=np.array([-a@b for a,b in zip(R,C)]),L=L,nl=nl);print(C[::6].round(3).tolist())

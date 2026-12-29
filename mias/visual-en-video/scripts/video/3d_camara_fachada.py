# camara del inicio: solo ladrillo y pilar (plano de fachada), nada de reflejos del cristal
import cv2,numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
A=np.array([1,1,-1.]);import sys;Z=np.load('vid/pose2.npz');G=np.load('vid/pose3.npz');GF={int(f):i for i,f in enumerate(G['f'])};F={int(f):i for i,f in enumerate(Z['f'])};BD=np.load('vid/borde.npy',allow_pickle=True).item();T0,T1=20,53;fr=list(range(T0,T1));E0=1.38
rd=lambda t:cv2.imread(f'vid/src/{t:03d}.png')
V=np.linspace(-.6,2.7,300)
def canto(t,y):
    if t<26:return np.full_like(np.asarray(y,float),2000.)
    if t>44:return np.full_like(np.asarray(y,float),-1.)
    q=(np.stack([np.full(300,-.36),V,np.full(300,E0)],1)*A)@Z['R'][F[t]].T+Z['t'][F[t]];q=q[q[:,2]>.1];p=q[:,:2]/q[:,2:]*1500+[540,960];k=np.argsort(p[:,1]);o,s,_=BD[t];return np.interp(y,p[k,1],p[k,0])+o+s*(np.asarray(y)-300)
cl=cv2.createCLAHE(3.,(8,8));g={t:cl.apply(cv2.cvtColor(rd(t),cv2.COLOR_BGR2GRAY)) for t in range(T0,46)};yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);M={}
for t in g:
    al=cv2.imread(f'vid/al/{t:03d}.png',0);M[t]=((cv2.dilate(al,np.ones((25,25)))<10)&(xx<canto(t,yy[:,0])[:,None]+9)&(yy<1500)).astype(np.uint8)
lk=dict(winSize=(41,41),maxLevel=3,criteria=(3,50,.003));obs=[]
def plano(p,a,b):      # donde cae en b un punto de la fachada visto en a, segun la camara actual
    R,T=G['R'][GF[a]],G['t'][GF[a]];C=-R.T@T;d=np.c_[(p[:,0]-540)/1500,(p[:,1]-960)/1500,np.ones(len(p))]@R;s_=(-E0-C[2])/d[:,2];X=(C+s_[:,None]*d)@G['R'][GF[b]].T+G['t'][GF[b]];return (X[:,:2]/X[:,2:]*1500+[540,960]).astype(np.float32)
nid=0
for a0 in range(T0,44):
    c=cv2.goodFeaturesToTrack(g[a0],160,.012,12,mask=M[a0]*255)
    if c is None:continue
    ids=np.arange(nid,nid+len(c));nid+=len(c);P=c;I=ids;pend=[(a0,i,*q) for i,q in zip(ids,c[:,0])];tr={}
    for b in range(a0+1,min(a0+6,45)):
        gs=plano(c[I-ids[0]][:,0],a0,b);
        if len(P) and b-1>a0:gs=gs+np.median(P[:,0]-plano(c[I-ids[0]][:,0],a0,b-1),0)
        src,im=(P,b-1);q0=gs[:,None].astype(np.float32);best=None
        for dy in(0,-22,22,-45,45):
            q1=q0+np.float32([0,dy]);q,s1,_=cv2.calcOpticalFlowPyrLK(g[im],g[b],src,q1.copy(),flags=4,**lk);r,s2,_=cv2.calcOpticalFlowPyrLK(g[b],g[im],q,src.copy(),flags=4,**lk);x,y=q[:,0,0],q[:,0,1];ok=(s1[:,0]>0)&(s2[:,0]>0)&(np.linalg.norm((r-src)[:,0],axis=1)<1)&(x>3)&(x<1076)&(y>3)&(y<1500);w=np.where(ok)[0];ok[w]&=M[b][y[w].astype(int),x[w].astype(int)]>0
            if ok.sum()<4:continue
            H_,inl=cv2.estimateAffine2D(src[ok],q[ok],method=cv2.RANSAC,ransacReprojThreshold=3.5)
            if inl is None:continue
            w=np.where(ok)[0];ok[w[inl[:,0]==0]]=False
            if ok.sum()>=4 and (best is None or ok.sum()>best[0]*1.15):best=(int(ok.sum()),ok,q)
        if best is None:break
        P,I=best[2][best[1]],I[best[1]];pend+=[(b,i,*q) for i,q in zip(I,P[:,0])];tr[b]=len(P)
    obs+=pend;print(a0,list(tr.values()),end='; ')
o=np.array(obs);n=np.bincount(o[:,1].astype(int));o=o[n[o[:,1].astype(int)]>=2];print('\nobs',len(o))
for t in range(26,45):      # el canto tambien cuenta: misma u en todos los fotogramas
    pass
# inicio: pose2 donde hay, constante hacia atras
R0=[(G['R'][GF[t]] if t<47 else Z['R'][F[t]]) for t in fr];C0=[-(R_.T@(G['t'][GF[t]] if t<47 else Z['t'][F[t]])) for t,R_ in zip(fr,R0)];v=.065
C0=np.array(C0)
for k,t in enumerate(fr):
    pass
rv=np.array([Ro.from_matrix(R).as_rotvec() for R in R0]);nf=len(fr);uid,pi=np.unique(o[:,1].astype(int),return_inverse=True);fi=(o[:,0]-T0).astype(int);N=len(uid)
def cast(p,R,C):d=R.T@np.array([(p[0]-540)/1500,(p[1]-960)/1500,1.]);s=(-E0-C[2])/d[2];return (C+s*d)[:2]
X=np.zeros((N,2))
for k in range(N):w=np.where(pi==k)[0];X[k]=np.clip(cast(o[w[-1],2:],R0[fi[w[-1]]],C0[fi[w[-1]]]),-6,6)
ey=np.arange(60,1400,120);ed=[(t-T0,float(canto(t,y)),float(y)) for t in range(28,45) for y in ey if cv2.dilate(cv2.imread(f'vid/al/{t:03d}.png',0),np.ones((9,9)))[int(y),int(np.clip(canto(t,y),0,1079))]<10 and 4<canto(t,y)<1076];ed=np.array(ed);ef=ed[:,0].astype(int)
def un(q):return q[:3*nf].reshape(-1,3),q[3*nf:6*nf].reshape(-1,3),q[6*nf:6*nf+2*N].reshape(-1,2),q[-1]
def res(q,raw=False):
    r,c,x,ue=un(q);R=Ro.from_rotvec(r).as_matrix();P=np.c_[x[pi],np.full(len(pi),-E0)];p=np.einsum('nij,nj->ni',R[fi],P-c[fi]);w=np.maximum(p[:,2],.05);e=np.stack([1500*p[:,0]/w+540-o[:,2],1500*p[:,1]/w+960-o[:,3]],1);l=np.maximum(np.linalg.norm(e,axis=1),1e-6)
    # canto vertical u=ue: el rayo del borde debe cortar la fachada en ue
    d=np.einsum('nji,nj->ni',R[ef],np.c_[(ed[:,1]-540)/1500,(ed[:,2]-960)/1500,np.ones(len(ed))]);s=(-E0-c[ef][:,2])/np.where(np.abs(d[:,2])<.02,.02,d[:,2]);eu=(c[ef][:,0]+s*d[:,0]-ue)*900
    if raw:return l,eu
    e=e*(np.sqrt(9*np.log1p(l**2/9))/l)[:,None];eu=np.sign(eu)*np.sqrt(16*np.log1p(eu**2/16))
    ac=np.diff(c,2,axis=0);k=np.array([t>=47 for t in fr]);return np.r_[e.ravel(),eu*1.2,(ac*[900,700,900]).ravel(),(np.diff(r,2,axis=0)*14).ravel(),((r-rv)[k]*4000).ravel(),((c-C0)[k]*2500).ravel()]
q0=np.r_[rv.ravel(),C0.ravel(),X.ravel(),float(G['U0'])];m=len(res(q0));S=lil_matrix((m,len(q0)),dtype=int);a=np.arange(len(o))
for h in range(3):
    for j in(0,1):S[2*a+j,3*fi+h]=1;S[2*a+j,3*nf+3*fi+h]=1
for h in(0,1):
    for j in(0,1):S[2*a+j,6*nf+2*pi+h]=1
b=2*len(o);a=np.arange(len(ed))
for h in range(3):S[b+a,3*ef+h]=1;S[b+a,3*nf+3*ef+h]=1
S[b+a,-1]=1;b+=len(ed);i=np.arange(3*(nf-2))
for of in(3*nf,0):
    for h in range(3):S[b+i,of+i+3*h]=1
    b+=len(i)
kk=np.array([3*k+h for k,t in enumerate(fr) if t>=47 for h in range(3)])
for of in(0,3*nf):S[b+np.arange(len(kk)),of+kk]=1;b+=len(kk)
s=least_squares(res,q0,jac_sparsity=S.tocsr(),max_nfev=120,x_scale=np.r_[np.full(3*nf,.02),np.full(3*nf,.05),np.full(2*N,.1),.05]);r,c,x,ue=un(s.x);l,eu=res(s.x,True)
print('err px mediana',np.median(l).round(2),'por fot',{t:round(float(np.median(l[fi==k])),1) for k,t in enumerate(fr) if (fi==k).any()});print('canto u=',round(ue,3),'desvio cm',(np.median(np.abs(eu))/9).round(2));print('cam u',{t:(c[k]*A).round(2).tolist() for k,t in enumerate(fr) if t%3==0})
R=Ro.from_rotvec(r).as_matrix();f=[];Rs=[];ts=[]
for t in list(range(T0,T1))+[int(q) for q in Z['f'] if q>=T1]:
    f.append(t)
    if t<T1:Rs.append(R[t-T0]);ts.append(-R[t-T0]@c[t-T0])
    else:Rs.append(Z['R'][F[t]]);ts.append(Z['t'][F[t]])
np.savez('vid/pose4.npz',f=f,R=Rs,t=ts,U0=ue)

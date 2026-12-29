import numpy as np,sys
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix
z=np.load('vid/pose.npz');F0={int(f):i for i,f in enumerate(z['f'])};fr=np.arange(28,86);A=np.array([1,1,-1.]);R=np.stack([z['R'][F0[t]] for t in fr]);tt=np.stack([z['t'][F0[t]] for t in fr]);C=-np.einsum('nji,nj->ni',R,tt)
o=np.load('vid/obs2.npy');n=np.bincount(o[:,1].astype(int));o=o[(n[o[:,1].astype(int)]>=4)|((o[:,0]<47)&(n[o[:,1].astype(int)]>=2))]
r0=np.random.default_rng(0);ln=n[o[:,1].astype(int)]          # tope de puntos por fotograma, prefiriendo los largos
u=np.unique(o[:,1].astype(int));u=u[np.argsort(-n[u]+r0.random(len(u)))];cnt=np.zeros(200,int);keep=set();by={k:[] for k in u}
for a in o:by[int(a[1])].append(int(a[0]))
for k in u:
    if min(cnt[f] for f in by[k])<110 or min(by[k])<47:keep.add(k);cnt[by[k]]+=1
o=o[[int(q) in keep for q in o[:,1]]]
fi=(o[:,0]-28).astype(int);uid,pi=np.unique(o[:,1].astype(int),return_inverse=True);nf=len(fr);E0,UR=1.38,4.2
def cast(p,R,C):
    d=np.array([(p[0]-540)/1500,(p[1]-960)/1500,1.]);D=A*(R.T@d);c_=A*C
    if c_[2]>E0 and D[2]<0:
        s=(E0-c_[2])/D[2];X=c_+s*D
        if not(0<X[0]<UR and X[1]>0):return X if s<6 else None
    b=None
    for ax,v in((2,0.),(1,0.),(0,0.),(1,2.7),(0,UR)):
        if abs(D[ax])>1e-6:
            s=(v-c_[ax])/D[ax];X=c_+s*D
            if s>.05 and -.05<=X[0]<=UR+.05 and -.05<=X[1]<=2.75 and X[2]>=-.05 and(b is None or s<b[0]):b=(s,X)
    return None if b is None else b[1]
X=np.zeros((len(uid),3));bad=np.zeros(len(uid),bool)
for k in range(len(uid)):
    w=np.where(pi==k)[0];w=w[len(w)//2];q=cast(o[w,2:4],R[fi[w]],C[fi[w]]);bad[k]=q is None;X[k]=0 if q is None else q*A
g=~bad[pi];o,fi,pi=o[g],fi[g],pi[g];uid,pi=np.unique(pi,return_inverse=True);X=X[uid];X0=X.copy();M=len(o);N=len(X);print('obs',M,'pts',N,'por fot',np.bincount(fi,minlength=nf).tolist())
a75=75-28;rv0=Ro.from_matrix(R).as_rotvec();q0=np.r_[rv0.ravel(),C.ravel(),X.ravel()]
WP=float(sys.argv[1]) if len(sys.argv)>1 else 4.;WC,WR=45.,5.;SC=3.
def raw(q):
    r=Ro.from_rotvec(q[:3*nf].reshape(-1,3)).as_matrix();c=q[3*nf:6*nf].reshape(-1,3);x=q[6*nf:].reshape(-1,3);p=np.einsum('nij,nj->ni',r[fi],x[pi]-c[fi]);w=np.maximum(p[:,2],.1);return np.stack([1500*p[:,0]/w+540-o[:,2],1500*p[:,1]/w+960-o[:,3]],1)
def res(q):
    e=raw(q);nr=np.maximum(np.linalg.norm(e,axis=1),1e-6);e=e*(np.sqrt(SC**2*np.log1p(nr**2/SC**2))/nr)[:,None];rr=q[:3*nf].reshape(-1,3);c=q[3*nf:6*nf].reshape(-1,3);x=q[6*nf:].reshape(-1,3)
    return np.r_[e.ravel(),((c[2:]-2*c[1:-1]+c[:-2])*WC*3).ravel(),((rr[2:]-2*rr[1:-1]+rr[:-2])*WR*3).ravel(),((x-X0)*WP*3).ravel(),(rr[a75]-rv0[a75])*2500,(c[a75]-C[a75])*600]
a=np.arange(M);r_,c_=[],[]
for k in range(3):
    for j in(0,1):
        for base in(3*fi+k,3*nf+3*fi+k,6*nf+3*pi+k):r_.append(2*a+j);c_.append(base)
b=2*M;i=np.arange(3*(nf-2))
for off in(3*nf,0):
    for h in range(3):r_.append(b+i);c_.append(off+i+3*h)
    b+=3*(nf-2)
i=np.arange(3*N);r_.append(b+i);c_.append(6*nf+i);b+=3*N;i=np.arange(3);r_+=[b+i,b+3+i];c_+=[3*a75+i,3*nf+3*a75+i]
r_,c_=np.concatenate(r_),np.concatenate(c_);S=coo_matrix((np.ones(len(r_)),(r_,c_)),shape=(b+6,len(q0))).tocsr()
e=np.linalg.norm(raw(q0),axis=1);print('antes: mediana',np.median(e).round(1),'p80',np.percentile(e,80).round(1))
s=least_squares(res,q0,jac_sparsity=S,max_nfev=45,x_scale=np.r_[np.full(3*nf,.01),np.full(3*nf,.03),np.full(3*N,.1)],method='trf',tr_solver='lsmr');q=s.x
e=np.linalg.norm(raw(q),axis=1);print('despues: mediana',np.median(e).round(2),'p80',np.percentile(e,80).round(1));print('por fotograma',{int(t):round(float(np.median(e[fi==t-28])),1) for t in fr if (fi==t-28).any()})
r=Ro.from_rotvec(q[:3*nf].reshape(-1,3)).as_matrix();c=q[3*nf:6*nf].reshape(-1,3);print('mov puntos',np.percentile(np.linalg.norm(q[6*nf:].reshape(-1,3)-X0,axis=1),[50,80,95]).round(2));print('cam',(c*A)[::6].round(2).tolist())
f=np.r_[26,27,fr];r=np.concatenate([z['R'][[F0[26],F0[27]]],r]);t2=-np.einsum('nij,nj->ni',r[2:],c);d=c[0]-C[0];C1=[-z['R'][F0[k]].T@z['t'][F0[k]]+d for k in(26,27)];t1=[-z['R'][F0[k]]@x for k,x in zip((26,27),C1)]
np.savez('vid/pose2.npz',f=f,R=r,t=np.r_[np.array(t1),t2],X=q[6*nf:].reshape(-1,3)*A)

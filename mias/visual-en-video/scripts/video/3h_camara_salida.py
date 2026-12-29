import numpy as np,cv2
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
o=np.load('vid/obs3.npy');Z=np.load('vid/pose2.npz');F={int(f):i for i,f in enumerate(Z['f'])};K=np.array([[1500,0,540],[0,1500,960],[0,0,1.]]);A=np.array([1,1,-1.])
Pm={t:(Z['R'][F[t]],Z['t'][F[t]]) for t in range(70,83)};by={}
for a in o:by.setdefault(int(a[1]),{})[int(a[0])]=a[2:]
X={}
def tri(d,mx=5):
    g=[q for q in d if q in Pm]
    if len(g)<3:return None
    c=[-Pm[q][0].T@Pm[q][1] for q in(g[0],g[-1])]
    M=[]
    for q in g:R,T=Pm[q];m=np.c_[R,T[:,None]];x,y=(d[q][0]-540)/1500,(d[q][1]-960)/1500;M+=[x*m[2]-m[0],y*m[2]-m[1]]
    v=np.linalg.svd(np.array(M))[2][-1];v=v[:3]/v[3];r=[(v-c[0]),(v-c[1])];an=np.degrees(np.arccos(np.clip(r[0]@r[1]/np.linalg.norm(r[0])/np.linalg.norm(r[1]),-1,1)))
    if an<1.2:return None
    for q in g:
        p=Pm[q][0]@v+Pm[q][1]
        if p[2]<.15 or p[2]>9 or np.hypot(*(p[:2]/p[2]*1500+[540,960]-d[q]))>mx:return None
    return v
for t in range(83,120):
    for k,d in by.items():
        if k not in X and t in d or (k in X and t in d and t%3==0):
            v=tri(d)
            if v is not None:X[k]=v
    k=[q for q in X if t in by[q]]
    if len(k)<8:print(t,'pocos',len(k));break
    P=np.array([X[q] for q in k]);u=np.array([by[q][t] for q in k]);R,T=Pm[t-1];ok,rv,tv,inl=cv2.solvePnPRansac(P,u,K,None,cv2.Rodrigues(R)[0],T.reshape(3,1).copy(),True,300,7.,.999,None,cv2.SOLVEPNP_ITERATIVE)
    if not ok or inl is None or len(inl)<8:print(t,'falla',len(k));break
    rv,tv=cv2.solvePnPRefineLM(P[inl[:,0]],u[inl[:,0]],K,None,rv,tv);Pm[t]=(cv2.Rodrigues(rv)[0],tv[:,0]);print(t,len(inl),'/',len(k),(-(Pm[t][0].T@Pm[t][1])*A).round(2).tolist(),end='; ')
TE=max(Pm);print('\nhasta',TE)
fr=list(range(72,TE+1));nf=len(fr)
for k,d in by.items():
    if k not in X:
        v=tri(d,9)
        if v is not None:X[k]=v
ks=[k for k in X if sum(q in fr for q in by[k])>=4];ks=sorted(ks,key=lambda k:-len(by[k]))[:1600];id_={k:i for i,k in enumerate(ks)};O=np.array([(q-72,id_[k],*by[k][q]) for k in ks for q in by[k] if q in fr]);fi,pi=O[:,0].astype(int),O[:,1].astype(int);N=len(ks);X0=np.array([X[k] for k in ks]);rv0=Ro.from_matrix(np.array([Pm[t][0] for t in fr])).as_rotvec();C0=np.array([-Pm[t][0].T@Pm[t][1] for t in fr]);fx=np.array([t<=79 for t in fr])
def raw(q):
    r=Ro.from_rotvec(q[:3*nf].reshape(-1,3)).as_matrix();c=q[3*nf:6*nf].reshape(-1,3);x=q[6*nf:].reshape(-1,3);p=np.einsum('nij,nj->ni',r[fi],x[pi]-c[fi]);w=np.maximum(p[:,2],.08);return np.stack([1500*p[:,0]/w+540-O[:,2],1500*p[:,1]/w+960-O[:,3]],1)
def res(q):
    e=raw(q);n=np.maximum(np.linalg.norm(e,axis=1),1e-6);e=e*(np.sqrt(9*np.log1p(n**2/9))/n)[:,None];r=q[:3*nf].reshape(-1,3);c=q[3*nf:6*nf].reshape(-1,3);x=q[6*nf:].reshape(-1,3);return np.r_[e.ravel(),(np.diff(c,2,axis=0)*180).ravel(),(np.diff(r,2,axis=0)*8).ravel(),((x-X0)*2).ravel(),((r-rv0)[fx]*3000).ravel(),((c-C0)[fx]*2000).ravel()]
q0=np.r_[rv0.ravel(),C0.ravel(),X0.ravel()];M=lil_matrix((len(res(q0)),len(q0)),dtype=np.int8);a=np.arange(len(O))
for h in range(3):
    for j in(0,1):M[2*a+j,3*fi+h]=1;M[2*a+j,3*nf+3*fi+h]=1;M[2*a+j,6*nf+3*pi+h]=1
b=2*len(O);i=np.arange(3*(nf-2))
for of in(3*nf,0):
    for h in range(3):M[b+i,of+i+3*h]=1
    b+=len(i)
i=np.arange(3*N);M[b+i,6*nf+i]=1;b+=3*N;kk=np.array([3*k+h for k in range(nf) if fx[k] for h in range(3)])
for of in(0,3*nf):M[b+np.arange(len(kk)),of+kk]=1;b+=len(kk)
s=least_squares(res,q0,jac_sparsity=M.tocsr(),max_nfev=25,x_scale=np.r_[np.full(3*nf,.02),np.full(3*nf,.05),np.full(3*N,.1)]);e=np.linalg.norm(raw(s.x),axis=1);print('err',np.median(e).round(2),{t:round(float(np.median(e[fi==k])),1) for k,t in enumerate(fr) if t>79 and (fi==k).any()})
R=Ro.from_rotvec(s.x[:3*nf].reshape(-1,3)).as_matrix();c=s.x[3*nf:6*nf].reshape(-1,3);print('cam',{t:(c[k]*A).round(2).tolist() for k,t in enumerate(fr) if t%4==0})
np.savez('vid/fin_pose.npz',f=fr,R=R,t=-np.einsum('nij,nj->ni',R,c),X=s.x[6*nf:].reshape(-1,3)*A)

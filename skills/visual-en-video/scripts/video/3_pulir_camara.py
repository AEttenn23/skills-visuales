import sys;sys.path.insert(0,'/home/claude/bb')
from geo import *
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix
z=np.load('vid/pose0.npz');fr=z['f'];K2=K.copy();K2[:2]/=2;obs=z['obs'];X=z['X'].copy()
keep=(fr>=26)&(fr<=89);fr=fr[keep];R=z['R'][keep];t=z['t'][keep];ix={int(f):i for i,f in enumerate(fr)}
C=-np.einsum('nji,nj->ni',R,t);o=obs[(obs[:,0]>=26)&(obs[:,0]<=89)];cnt=np.bincount(o[:,1].astype(int),minlength=len(X));o=o[cnt[o[:,1].astype(int)]>=5]
fi=np.array([ix[int(q)] for q in o[:,0]]);uid,pi=np.unique(o[:,1].astype(int),return_inverse=True);X=X[uid];nf=len(fr);np_=len(X);M_=len(o);print('obs',M_,'pts',np_)
q0=np.concatenate([Ro.from_matrix(R).as_rotvec().ravel(),C.ravel(),X.ravel()]);X0=X.copy();a75=ix[75]
def res(q):
    rr=q[:3*nf].reshape(-1,3);r=Ro.from_rotvec(rr).as_matrix();c=q[3*nf:6*nf].reshape(-1,3);x=q[6*nf:].reshape(-1,3);p=np.einsum('nij,nj->ni',r[fi],x[pi]-c[fi]);w=np.maximum(p[:,2],.1)
    e=np.stack([K2[0,0]*p[:,0]/w+K2[0,2]-o[:,2],K2[1,1]*p[:,1]/w+K2[1,2]-o[:,3]],1);nrm=np.maximum(np.sqrt((e**2).sum(1)),1e-6);e=e*(np.sqrt(4*np.log1p(nrm**2/4))/nrm)[:,None]
    return np.concatenate([e.ravel(),((c[2:]-2*c[1:-1]+c[:-2])*60).ravel(),((rr[2:]-2*rr[1:-1]+rr[:-2])*40).ravel(),((x-X0)*.5).ravel(),(rr[a75]-q0[3*a75:3*a75+3])*3000,(c[a75]-C[a75])*3000])
r_,c_=[],[];a=np.arange(M_)
for k in range(3):
    for j in(0,1):
        for base in(3*fi+k,3*nf+3*fi+k,6*nf+3*pi+k):r_.append(2*a+j);c_.append(base)
b=2*M_
for off in(3*nf,0):
    for h in range(3):
        i=np.arange(3*(nf-2));r_.append(b+i);c_.append(off+i+3*h)
    b+=3*(nf-2)
i=np.arange(3*np_);r_.append(b+i);c_.append(6*nf+i);b+=3*np_
for k in range(3):r_+=[np.array([b+k]),np.array([b+3+k])];c_+=[np.array([3*a75+k]),np.array([3*nf+3*a75+k])]
r_,c_=np.concatenate(r_),np.concatenate(c_);S=coo_matrix((np.ones(len(r_)),(r_,c_)),shape=(b+6,len(q0))).tocsr()
s=least_squares(res,q0,jac_sparsity=S,max_nfev=14,x_scale=np.concatenate([np.full(3*nf,.01),np.full(3*nf,.03),np.full(3*np_,.1)]),method='trf',tr_solver='lsmr');q=s.x
r=Ro.from_rotvec(q[:3*nf].reshape(-1,3)).as_matrix();c=q[3*nf:6*nf].reshape(-1,3);e=res(q)[:2*M_].reshape(-1,2);print('error mediano px',np.median(np.linalg.norm(e,axis=1)))
np.savez('vid/pose.npz',f=fr,R=r,t=-np.einsum('nij,nj->ni',r,c));print((c*[1,1,-1])[::5].round(2).tolist())

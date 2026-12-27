import sys;sys.path.insert(0,'/home/claude/bb')
from geo import *
import glob
K2=K.copy();K2[:2]/=2;Ki=np.linalg.inv(K2);E0,UR=1.38,4.2
R75=np.stack([u_,v_,-n],1);assert np.linalg.det(R75)>0;F_=np.array([1,1,-1.]);t75=O.copy()          # X_cam=R*[u,v,e]+t
im={i:cv2.imread(f'fr/{i+1:03d}.jpg',0) for i in range(0,120)}
cl=cv2.createCLAHE(3.,(8,8));im={k:cl.apply(v) for k,v in im.items()}
def pm(i):
    m=cv2.resize(cv2.imread(f'vid/al/{i:03d}.png',0),(540,960));return cv2.dilate((m>20).astype(np.uint8),np.ones((13,13)))
def cast(p,R,t):
    X=cast_(p,R,t);return None if X is None else X*F_
def cast_(p,R,t):
    d=(Ki@np.array([p[0],p[1],1.]));D=F_*(R.T@d);C=F_*(-R.T@t);best=None
    # exterior: marco de la fachada
    if C[2]>E0 and D[2]<0:
        s=(E0-C[2])/D[2];X=C+s*D
        if not(0<X[0]<UR and X[1]>0):return X if s<6 else None
    c=[]
    for ax,val in((2,0.),(1,0.),(0,0.),(1,2.7),(0,UR)):
        if abs(D[ax])>1e-6:
            s=(val-C[ax])/D[ax]
            if s>.05:c.append((s,C+s*D))
    c.sort(key=lambda q:q[0])
    for s,X in c:
        if -.05<=X[0]<=UR+.05 and -.05<=X[1]<=2.75 and X[2]>=-.05:return X
    return None
lk=dict(winSize=(25,25),maxLevel=4,criteria=(3,40,.01))
obs=[];X3=[]
def run(step,end):
    R,t=R75.copy(),t75.copy();pts=np.zeros((0,2),np.float32);ids=[];P={75:(R,t)};i=75
    while i!=end:
        if len(pts)<330:
            m=(1-pm(i))*255
            for q in pts:cv2.circle(m,(int(q[0]),int(q[1])),9,0,-1)
            new=cv2.goodFeaturesToTrack(im[i],380-len(pts),.002,8,mask=m)
            for q in(new[:,0] if new is not None else []):
                X=cast(q,R,t)
                if X is None:continue
                ids.append(len(X3));X3.append(X);obs.append((i,ids[-1],q[0],q[1]));pts=np.vstack([pts,q[None]])
        j=i+step;
        if len(pts)==0:P[j]=(R,t);i=j;continue
        p2,st,_=cv2.calcOpticalFlowPyrLK(im[i],im[j],pts.astype(np.float32)[:,None],None,**lk);pb,sb,_=cv2.calcOpticalFlowPyrLK(im[j],im[i],p2,None,**lk)
        ok=(st[:,0]>0)&(sb[:,0]>0)&(np.linalg.norm(pb[:,0]-pts,axis=1)<1.2);p2=p2[:,0];m=pm(j)
        ok&=(p2[:,0]>3)&(p2[:,0]<536)&(p2[:,1]>3)&(p2[:,1]<956);ok[ok]&=m[p2[ok,1].astype(int),p2[ok,0].astype(int)]==0
        pts=p2[ok];ids=[q for q,o_ in zip(ids,ok) if o_];A=np.array([X3[q] for q in ids])
        rv,_=cv2.Rodrigues(R);good=None
        if len(ids)>=8:
            s,rv,tv,inl=cv2.solvePnPRansac(A.astype(np.float64),pts.astype(np.float64),K2,None,rv,t.reshape(3,1).copy(),True,400,3.0,.995,flags=cv2.SOLVEPNP_ITERATIVE)
            if s and inl is not None and len(inl)>6:
                R=cv2.Rodrigues(rv)[0];t=tv[:,0];good=len(inl);k=set(inl[:,0].tolist());pts=np.array([q for a_,q in enumerate(pts) if a_ in k],np.float32);ids=[q for a_,q in enumerate(ids) if a_ in k]
        P[j]=(R,t)
        for q,p in zip(ids,pts):obs.append((j,q,p[0],p[1]))
        C=F_*(-R.T@t);print(j,'n',len(ok),'inl',good,'cam u,v,e',C.round(2));i=j
    return P
P=run(-1,26);P.update(run(1,100))
np.savez('vid/pose0.npz',f=np.array(sorted(P)),R=np.stack([P[k][0] for k in sorted(P)]),t=np.stack([P[k][1] for k in sorted(P)]),obs=np.array(obs),X=np.array(X3))

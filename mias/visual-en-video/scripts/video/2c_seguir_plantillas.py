# seguimiento desde plantillas fijas: cada 2 fotogramas elige esquinas buenas y las busca en los 7 de antes y despues
import cv2,numpy as np
T0,T1=26,114;S=.5;Z=np.load('vid/pose9.npz');F={int(f):i for i,f in enumerate(Z['f'])};K=np.array([[1500.,0,540],[0,1500,960],[0,0,1]]);Ki=np.linalg.inv(K)
AL=np.memmap('vid/all.raw',np.uint16,'r').reshape(-1,1920,1080,3);cl=cv2.createCLAHE(2.5,(6,6))
def im(t):
    q=cv2.GaussianBlur(np.asarray(AL[t],np.float32)/65535,(0,0),1.2);q=cv2.resize(q,None,fx=S,fy=S,interpolation=cv2.INTER_AREA).max(2);return cl.apply((np.clip(q*1.05,0,1)*255).astype(np.uint8))      # HLG: ya es casi logaritmico
I={t:im(t) for t in range(T0,T1)};M={t:cv2.dilate((cv2.resize(cv2.imread(f'vid/m4/{t:03d}.png',0),None,fx=S,fy=S)>12).astype(np.uint8),np.ones((13,13))) for t in range(T0,T1)}
lk=dict(winSize=(27,27),maxLevel=4,criteria=(3,60,.003));obs=[];nid=0;cnt={}
P8=np.load('vid/pose8.npz')
for s in range(T0,T1,2):
    f=(1-M[s])*255;new=[];e=cv2.cornerMinEigenVal(I[s],9)
    for y in range(0,960,120):
        for x in range(0,540,108):
            z=np.zeros_like(f);z[y:y+120,x:x+108]=f[y:y+120,x:x+108];c=cv2.goodFeaturesToTrack(I[s],7,.05,7,mask=z,blockSize=7)
            if c is not None:new.append(c[e[c[:,0,1].astype(int),c[:,0,0].astype(int)]>6e-4])
    if not new:continue
    p=np.concatenate(new).astype(np.float32);ids=np.arange(nid,nid+len(p));nid+=len(p);obs+=[(s,i,*(q/S)) for i,q in zip(ids,p[:,0])]
    for sg in(1,-1):
        ok=np.ones(len(p),bool);last=None
        for k in range(1,8):
            t=s+sg*k
            if not T0<=t<T1:break
            H=np.diag([S,S,1])@K@Z['R'][F[t]]@Z['R'][F[s]].T@Ki@np.diag([1/S,1/S,1]);g=cv2.perspectiveTransform(p,H).astype(np.float32)
            if last is not None:g=g+last*k/(k-1)
            best=None
            for r in range(3):          # el error comun del giro se corrige y se repite
                q,a,_=cv2.calcOpticalFlowPyrLK(I[s],I[t],p,g.copy(),flags=4,**lk);b,a2,er=cv2.calcOpticalFlowPyrLK(I[t],I[s],q,p.copy(),flags=4,**lk);o=ok&(a[:,0]>0)&(a2[:,0]>0)&(np.linalg.norm((b-p)[:,0],axis=1)<.6)
                if best is None or o.sum()>best[1].sum():best=(q,o)
                if o.sum()<6:break
                g=np.where(o[:,None,None],q,g+np.median((q-g)[o],0))
            q,o=best;x,y=q[:,0,0],q[:,0,1];o&=(x>4)&(x<536)&(y>4)&(y<956);w=np.where(o)[0];o[w]&=M[t][y[w].astype(int),x[w].astype(int)]==0
            if o.sum()>=8:
                _,inl=cv2.findFundamentalMat(p[o][:,0],q[o][:,0],cv2.FM_RANSAC,1.5,.99)
                if inl is not None and len(inl)==o.sum():w=np.where(o)[0];o[w[inl[:,0]==0]]=False
            H0=cv2.perspectiveTransform(p,H);last=(q-H0) if o.sum() else np.zeros_like(q);med=np.median(last[o],0) if o.sum() else 0;last=np.where(o[:,None,None],last,med).astype(np.float32)
            obs+=[(t,i,*(z/S)) for i,z in zip(ids[o],q[o][:,0])];cnt[(s,sg*k)]=int(o.sum());ok=o|(ok&(k<2))
np.save('vid/obs5.npy',np.array(obs));o=np.array(obs);i,c=np.unique(o[:,1],return_counts=True);L=dict(zip(i,c))
print(len(o),(c>=3).sum());print({t:sum(L[k]>=3 for k in o[o[:,0]==t][:,1]) for t in range(T0,T1)})
print({s:(cnt.get((s,-1)),cnt.get((s,1)),cnt.get((s,3))) for s in range(T0,T1,2)})

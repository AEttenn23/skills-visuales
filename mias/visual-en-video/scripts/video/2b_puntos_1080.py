import cv2,numpy as np
T0,T1=28,86
cl=cv2.createCLAHE(4.,(10,10));im={}
def g(t):
    if t not in im:im[t]=cl.apply(cv2.cvtColor(cv2.imread(f'vid/src/{t:03d}.png'),cv2.COLOR_BGR2GRAY))
    return im[t]
def mk(t):
    m=cv2.imread(f'vid/al/{t:03d}.png',0);return cv2.dilate((m>15).astype(np.uint8),np.ones((37,37)))
lk=dict(winSize=(35,35),maxLevel=6,criteria=(3,50,.005))
obs=[];nid=0
def paso(a,b,p,guess=None):
    q,s,_=cv2.calcOpticalFlowPyrLK(g(a),g(b),p,None if guess is None else guess.copy(),flags=0 if guess is None else 4,**lk);r,s2,_=cv2.calcOpticalFlowPyrLK(g(b),g(a),q,None if guess is None else p.copy(),flags=0 if guess is None else 4,**lk);return q,(s[:,0]>0)&(s2[:,0]>0)&(np.linalg.norm((r-p)[:,0],axis=1)<1.)
P=np.zeros((0,1,2),np.float32);I=np.zeros(0,int);mv=None
for t in range(T0,T1):
    m=1-mk(t);n0=len(P)
    if len(P)<700:
        f=m*255
        for q in P[:,0]:cv2.circle(f,(int(q[0]),int(q[1])),11,0,-1)
        new=[]
        for y0 in range(0,1920,240):          # reparto por zonas para no depender de una sola
            for x0 in range(0,1080,270):
                z=np.zeros_like(f);z[y0:y0+240,x0:x0+270]=f[y0:y0+240,x0:x0+270]
                c=cv2.goodFeaturesToTrack(g(t),30,.02,11,mask=z)
                if c is not None:
                    e=cv2.cornerMinEigenVal(g(t),7)[c[:,0,1].astype(int),c[:,0,0].astype(int)];new.append(c[e>2e-4])
        if new:
            c=np.concatenate(new);P=np.concatenate([P,c]).astype(np.float32);ids=np.arange(nid,nid+len(c));nid+=len(c);I=np.concatenate([I,ids]);obs+=[(t,i,*q) for i,q in zip(ids,c[:,0])]
    if t==T1-1:break
    q,ok=paso(t,t+1,P);d=(q-P)[ok][:,0]
    if len(d)>8:          # segunda pasada con el movimiento comun como pista
        md=np.median(d,0);q2,ok2=paso(t,t+1,P,P+md.astype(np.float32));u=ok2&~ok;q[u]=q2[u];ok|=ok2
    m=mk(t+1);x,y=q[:,0,0],q[:,0,1];ok&=(x>8)&(x<1072)&(y>8)&(y<1912);w=np.where(ok)[0];ok[w]&=m[y[w].astype(int),x[w].astype(int)]==0
    if ok.sum()>12:
        Hm,inl=cv2.findHomography(P[ok],q[ok],cv2.RANSAC,14.)
        if inl is not None:w=np.where(ok)[0];ok[w[inl[:,0]==0]]=False
    P,I=q[ok],I[ok];obs+=[(t+1,i,*z) for i,z in zip(I,P[:,0])];print(t+1,len(P),end='; ');im.pop(t-1,None)
np.save('vid/obs2.npy',np.array(obs))

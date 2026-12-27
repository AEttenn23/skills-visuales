# canto real del pilar: se mide en cada fotograma y se compara con el borde 3D u=U0
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as g1
Z=np.load('vid/pose2.npz');F={int(f):i for i,f in enumerate(Z['f'])};A=np.array([1,1,-1.]);V=np.linspace(-.6,2.7,400)
def ln(t,U):
    q=(np.stack([np.full(400,U),V,np.full(400,1.38)],1)*A)@Z['R'][F[t]].T+Z['t'][F[t]];q=q[q[:,2]>.1];p=q[:,:2]/q[:,2:]*1500+[540,960];k=np.argsort(p[:,1]);return lambda y:np.interp(y,p[k,1],p[k,0])
best=None
def med(U,W=70):
    R={}
    for t in range(26,45):
        i=cv2.GaussianBlur(cv2.imread(f'vid/src/{t:03d}.png'),(0,0),2.5).astype(float);al=cv2.imread(f'vid/al/{t:03d}.png',0);L=ln(t,U);pts=[]
        w=i[...,2]*.7+i[...,1]*.3-i[...,0]*1.0          # calido (pilar) contra frio/negro (panel)
        for y in range(10,1500,12):
            x=L(y);a,b=int(x-W),int(x+W)
            if a<6 or b>1070:continue
            if al[y,a:b].max()>10:continue
            s=w[y,a:b];d=s[:-10]-s[10:];k=int(np.argmax(d))
            if d[k]>18:pts.append((y,a+k+5-x,d[k]))
        if len(pts)>12:
            p=np.array(pts);m=np.median(p[:,1]);o=np.abs(p[:,1]-m)<25;R[t]=(m,np.abs(p[o,1]-np.median(p[o,1])).mean(),int(o.sum()),np.polyfit(p[o,0],p[o,1],1))
    return R
for U in(-.32,-.36,-.40):
    R=med(U);print(U,{t:(round(v[0]),round(v[1]),v[2]) for t,v in R.items()})
U=-.36;OF=np.arange(-110,111,3);SL=np.arange(-.16,.161,.02);TT=list(range(26,45));SC=[]
for t in TT:
    i=cv2.GaussianBlur(cv2.imread(f'vid/src/{t:03d}.png'),(0,0),2.5).astype(np.float32);al=cv2.dilate(cv2.imread(f'vid/al/{t:03d}.png',0),np.ones((25,25)));L=ln(t,U)
    w=i[...,2]*.55+i[...,1]*.45-i[...,0]*.75;w=w/ (12+cv2.GaussianBlur(np.abs(w),(0,0),40));gx=np.zeros_like(w);gx[:,7:-7]=w[:,:-14]-w[:,14:];ys=np.arange(10,1500,10);x0=L(ys);S=np.full((len(OF),len(SL)),0.)
    for a,o in enumerate(OF):
        for b,s in enumerate(SL):
            x=x0+o+s*(ys-300);k=(x>8)&(x<1071);k[k]&=al[ys[k],x[k].astype(int)]<10
            if k.sum()>6:S[a,b]=np.clip(gx[ys[k],x[k].astype(int)],-.3,.8).sum()/len(ys)**.5/max(k.sum(),12)**.5
    SC.append(S)
M=np.array([s.max(1) for s in SC]);D=np.abs(OF[:,None]-OF[None])*.0032;c=M[0].copy();bk=[]
for m in M[1:]:q=c[None]-D;j=q.argmax(1);bk.append(j);c=q.max(1)+m
p=[int(c.argmax())]
for j in bk[::-1]:p.append(int(j[p[-1]]))
p=p[::-1];R={t:(int(OF[k]),round(float(SL[SC[n][k].argmax()]),2),round(float(M[n][k]),2)) for n,(t,k) in enumerate(zip(TT,p))};print(R);np.save('vid/borde.npy',R,allow_pickle=True)
r=[]
for t in TT[::1][:18]:
    i=cv2.imread(f'vid/src/{t:03d}.png');L=ln(t,U);o,s,_=R[t]
    for y in range(0,1920,14):
        for x,c in((L(y),(0,0,255)),(L(y)+o+s*(y-300),(0,255,0))):
            if 0<x<1080:cv2.circle(i,(int(x),y),4,c,-1)
    cv2.putText(i,str(t),(20,1880),0,3,(0,255,0),6);r.append(cv2.resize(i[:1300],(266,320),interpolation=cv2.INTER_AREA))
cv2.imwrite('vid/test/w.jpg',np.vstack([np.hstack(r[:9]),np.hstack(r[9:])]))

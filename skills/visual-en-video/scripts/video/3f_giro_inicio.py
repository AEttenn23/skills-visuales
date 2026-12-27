# corrige solo el giro de la camara en cada fotograma, con la fachada enderezada como referencia
import re
s=open('/home/claude/vid/dens.py').read();exec(s.split("for it in range(4):")[0])
from scipy.spatial.transform import Rotation as Ro
TA,TB=25,40
def alinea(RR,TT,modo):
    D={t:rect(RR[F[t]],TT[F[t]],t) for t in range(TA,TB)};N={t:nz(D[t][0],D[t][1]) for t in D};OUT={};sz=(len(U),len(V));fl=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP
    I=np.eye(3,dtype=np.float32)[:2]
    for lado in(list(range(31,TB)),list(range(29,TA-1,-1))):
        acc=N[30]*1.;wa=D[30][1].astype(np.float32);g=I
        for t in lado:
            ref=(acc/np.maximum(wa,1e-3)).astype(np.float32);mr=(wa>.3).astype(np.uint8);best=None
            for dy in(0,-8,8,-16,16):
                for dx in(0,-8,8):
                    w=g.copy();w[0,2]+=dx;w[1,2]+=dy
                    try:c,w=cv2.findTransformECCWithMask(ref,N[t],mr,D[t][1],w,cv2.MOTION_TRANSLATION,(3,40,1e-4),5)
                    except cv2.error:continue
                    if best is None or c>best[0]:best=(c,w)
            if best is None or best[0]<.4 or np.abs(best[1][:,2]-g[:,2]).max()>24:OUT[t]=(0 if best is None else best[0],None);continue
            c,w=best
            try:c2,w2=cv2.findTransformECCWithMask(ref,N[t],mr,D[t][1],w.copy(),cv2.MOTION_EUCLIDEAN,(3,60,1e-5),5);w=w2 if c2>c and abs(w2[0,1])<.08 else w
            except cv2.error:pass
            g=w;OUT[t]=(c,w);a=cv2.warpAffine(N[t],w,sz,flags=fl);b=cv2.warpAffine(D[t][1].astype(np.float32),w,sz,flags=fl);acc=acc*.7+a;wa=wa*.7+b
    OUT[30]=(1.,I);return D,OUT
R0=RR.copy()
for it in range(3):
    D,O=alinea(RR,TT,it);print(it,{t:(round(float(O[t][0]),2),None if O[t][1] is None else (O[t][1]@[600,300,1]-[600,300]).round(1).tolist()) for t in sorted(O)})
    for t,(c,w) in O.items():
        if w is None:continue
        R,T=RR[F[t]],TT[F[t]];C=-R.T@T;m=cv2.erode(D[t][1],np.ones((9,9)));ys,xs=np.where(m[::20,::20]>0);ys=ys*20.;xs=xs*20.          # puntos vistos en t; su sitio en la referencia es W^-1
        if len(xs)<8:continue
        iw=cv2.invertAffineTransform(w);p=np.c_[xs,ys,np.ones(len(xs))]@iw.T;P=np.c_[p[:,0]/S+U[0],p[:,1]/S+V[0],np.full(len(p),-1.38)]
        px=np.c_[D[t][2][ys.astype(int),xs.astype(int)],D[t][3][ys.astype(int),xs.astype(int)]];a=np.c_[(px[:,0]-540)/1500,(px[:,1]-960)/1500,np.ones(len(px))];a/=np.linalg.norm(a,axis=1,keepdims=True);b=P-C;b/=np.linalg.norm(b,axis=1,keepdims=True)
        Q,_=Ro.align_vectors(a,b);dl=(Q*Ro.from_matrix(R).inv()).as_rotvec();dl[2]*=.6;RR[F[t]]=(Ro.from_rotvec(dl)*Ro.from_matrix(R)).as_matrix();TT[F[t]]=-RR[F[t]]@C
d={t:(Ro.from_matrix(RR[F[t]])*Ro.from_matrix(R0[F[t]]).inv()).as_rotvec() for t in range(TA,TB)};print('giro px (pitch,yaw), roll grados',{t:(v[:2]*1500).round().tolist()+[round(float(np.degrees(v[2])),2)] for t,v in d.items()})
np.savez('/home/claude/vid/pose6.npz',f=f,R=RR,t=TT,U0=.328)
q=[]
for t in range(25,40):r_,m,_,_=rect(RR[F[t]],TT[F[t]],t);r_=cv2.resize((r_*m).astype(np.uint8),(300,284),interpolation=cv2.INTER_AREA);cv2.putText(r_,str(t),(4,18),0,.5,255,1);[cv2.line(r_,(x,0),(x,284),200,1) for x in(150,232)];cv2.line(r_,(0,90),(300,90),200,1);q.append(r_)
cv2.imwrite('/home/claude/vid/test/r.jpg',np.vstack([np.hstack(q[:8]),np.hstack(q[8:]+[q[0]*0])]))

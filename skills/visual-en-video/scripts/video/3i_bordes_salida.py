# bordes reales del hueco al salir: canto de la pared (J), filo bajo del cartel (S) y tubo de la izquierda (L)
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as g1
J={84:((889,0),(1075,945)),87:((670,0),(956,1552)),90:((511,0),(783,1575)),92:((450,0),(680,1462)),94:((396,0),(640,1450)),96:((400,292),(472,821)),98:((367,247),(454,900)),100:((364,405),(425,979)),102:((385,585),(432,990)),104:((425,742),(452,1057)),106:((448,832),(468,1114)),109:((459,900),(477,1159)),112:((466,990),(477,1170))}
Sg={84:((259,0),(0,383)),87:((432,0),(0,551)),90:((511,0),(0,675)),92:((463,135),(0,742)),94:((418,214),(0,788)),96:((400,337),(0,889)),98:((382,450),(0,1046)),100:((385,590),(0,1125)),102:((389,697),(50,1181)),104:((430,832),(124,1282)),106:((454,945),(157,1350)),109:((463,1024),(191,1422)),112:((472,1159),(230,1560))}
Lx={84:-20,100:-5,102:36,104:100,106:146,109:190,112:232}
def lin(d):          # recta como x=a+b*y (J) o y=a+b*x (S)
    return {t:v for t,v in d.items()}
kJ=np.array(sorted(J));aJ=np.array([[ (p[0]*(q[1]) - q[0]*p[1])/(q[1]-p[1]) if True else 0,(q[0]-p[0])/(q[1]-p[1])] for p,q in (J[t] for t in kJ)],float);aJ[:,0]=[J[t][0][0]-b*J[t][0][1] for t,(_,b) in zip(kJ,aJ)]
kS=np.array(sorted(Sg));aS=np.array([[p[1]-(q[1]-p[1])/(q[0]-p[0])*p[0],(q[1]-p[1])/(q[0]-p[0])] for p,q in (Sg[t] for t in kS)],float)
R={}
for t in range(84,113):
    j=[np.interp(t,kJ,aJ[:,i]) for i in(0,1)];s=[np.interp(t,kS,aS[:,i]) for i in(0,1)];im=cv2.GaussianBlur(cv2.imread(f'vid/bh/s{t:03d}.png'),(0,0),2).astype(np.float32);al=cv2.dilate(cv2.imread(f'vid/al/{t:03d}.png',0),np.ones((21,21)));lum=im@np.float32([.1,.6,.3])
    # J: claro a la izquierda, oscuro a la derecha, entre el cartel y la cabeza
    ang=lambda dy,x0,b:None
    ys=np.arange(0,1500,8);best=(-1,0,0);yc=700.
    inter=(s[0]+s[1]*j[0])/(1-s[1]*j[1])          # y del cruce cartel-canto
    ys=ys[(ys>inter+10)]
    for o in range(-75,76,3):
        for db in(-.05,-.03,-.015,0,.015,.03,.05):
            x=j[0]+j[1]*ys+o+db*(ys-yc);k=(x>12)&(x<1068);
            if k.sum()<5:continue
            y_,x_=ys[k],x[k].astype(int);m=al[y_,x_]<10
            if m.sum()<5:continue
            y_,x_=y_[m],x_[m];g=np.clip(np.log(lum[y_,x_-8]+8)-np.log(lum[y_,x_+8]+8),-.3,1.2);v=g.mean()*min(1,m.sum()/12)**.3-abs(o)*.0006-abs(db)*.8
            if v>best[0]:best=(v,o,db)
    J_=(j[0]+best[1]-best[2]*yc,j[1]+best[2]) if best[0]>.18 else tuple(j)
    # S: el amarillo/rojo arriba, techo blanco debajo
    war=(im[...,2]*.5+im[...,1]*.5-im[...,0]);b2=(-1,0,0);xs=np.arange(8,1000,6);xc=220.
    for o in range(-84,85,3):
        for db in(-.06,-.03,0,.03,.06):
            y=s[0]+s[1]*xs+o+db*(xs-xc);k=(y>14)&(y<1500)&(xs<J_[0]+J_[1]*y-6)
            if k.sum()<5:continue
            y_,x_=y[k].astype(int),xs[k];m=al[y_,x_]<10
            if m.sum()<5:continue
            y_,x_=y_[m],x_[m];g=np.clip((war[y_-11,x_]-war[np.minimum(y_+11,1919),x_])/40,-.4,1.3);v=g.mean()-abs(o)*.0008-abs(db)*.5
            if v>b2[0]:b2=(v,o,db)
    S_=(s[0]+b2[1]-b2[2]*xc,s[1]+b2[2]) if b2[0]>.2 else tuple(s)
    R[t]=(J_,S_,float(np.interp(t,sorted(Lx),[Lx[q] for q in sorted(Lx)])),best[0],b2[0]);print(t,'J',round(best[0],2),best[1],best[2],'S',round(b2[0],2),b2[1],b2[2])
np.save('vid/hueco.npy',{t:v[:3] for t,v in R.items()},allow_pickle=True);q=[]
for t in range(84,113,2):
    i=cv2.imread(f'vid/bh/s{t:03d}.png');(ja,jb),(sa,sb),l,*_=R[t]
    cv2.line(i,(int(ja),0),(int(ja+jb*1900),1900),(0,255,0),4);cv2.line(i,(0,int(sa)),(1080,int(sa+sb*1080)),(255,255,0),4);cv2.line(i,(int(l),0),(int(l),1900),(255,0,255),4);cv2.putText(i,str(t),(800,90),0,3,(0,255,0),6);q.append(cv2.resize(i[:1500],(310,430),interpolation=cv2.INTER_AREA))
q.append(q[0]*0);cv2.imwrite('vid/test/h.jpg',np.vstack([np.hstack(q[:8]),np.hstack(q[8:16])]))

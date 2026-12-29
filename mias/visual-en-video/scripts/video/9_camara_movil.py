# camara de movil: exposicion automatica con retraso, balance de blancos tardio y respiracion del enfoque
import cv2,numpy as np,sys
from scipy.interpolate import PchipInterpolator as P
from scipy.ndimage import gaussian_filter1d as g1
src,out=sys.argv[1:3];T=np.arange(120)
EV=P([0,20,30,37,42,46,50,54,58,64,69,73,77,80,88,94,100,106,112,119],[0,0,-.06,-.30,-.42,-.10,.34,.36,.18,.10,-.22,-.18,-.06,-.03,-.12,-.10,.10,.34,.20,.08])(T)
r=np.random.default_rng(9);EV=.6*EV+.4*EV[np.minimum((T//2)*2,119)]+g1(r.normal(0,1,120),1.5)*.022      # corrige a pequeños pasos
WB=P([0,34,44,56,66,80,94,108,119],[0,.10,1.,.15,-.25,-.1,-.1,.55,.12])(T)       # + = calido de la calle, aun sin corregir
FO=((0,0),(54,0),(56,.10),(58,.42),(60,.78),(61.5,.88),(63,.80),(65,.42),(66.5,.10),(67.5,.0),(69,.13),(70.5,.10),(72,0),(200,0));H,W=1920,1080
for t in ([int(q) for q in sys.argv[3].split(',')] if len(sys.argv)>3 else T):
    i=cv2.imread(f'{src}/{t:03d}.png').astype(np.float32)/255;l=i**2.2;g=2**EV[t];wb=np.array([1-.060*WB[t],1,1+.045*WB[t]],np.float32);l=l*g*wb
    m=l.max(2,keepdims=True);l=l*np.where(m>.7,(.7+.3*np.tanh((m-.7)/.3))/np.maximum(m,1e-4),1)      # las luces altas ruedan, no se cortan
    e=np.clip(l,0,1)**(1/2.2)
    if g>1:e+=cv2.GaussianBlur(np.random.default_rng(t).normal(0,1,(H,W)).astype(np.float32),(0,0),.9)[...,None]*2*.020*(g-1)*(1-e.mean(2,keepdims=True))   # ganancia = ruido
    f=np.interp(t,*zip(*FO));z=1.004+.016*f+(.013*np.exp(-(t-53)/2.4) if t>=53 else 0);e=cv2.warpAffine(e,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f'{out}/{t:03d}.png',(np.clip(e,0,1)*255+.5).astype(np.uint8),[16,1])

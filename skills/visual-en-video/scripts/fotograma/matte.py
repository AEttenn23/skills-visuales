import cv2,numpy as np
from scipy.interpolate import PchipInterpolator as PI
H,W=1920,1080;G=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s)
z=np.load('fr/lay_v.npz');a=z['a'][...,0].astype(np.float32);y,x=np.mgrid[0:H,0:W].astype(np.float32);R=np.arange(H)
def right(a,pts,soft):
    p=np.array(pts,float);e=PI(p[:,0],p[:,1])(np.clip(R,p[0,0],p[-1,0]))[:,None];w=((R>=p[0,0])&(R<=p[-1,0]))[:,None]
    k=np.clip((e+soft/2-x)/soft,0,1);lim=x>(e-60);return np.where(w,np.where(lim,k,np.maximum(a,np.where(x>e-140,1,0))),a)
# pelo: nucleo solido (los pelos sueltos van aparte)
a=right(a,[(862,560),(877,566),(902,574),(930,571),(952,565),(972,559),(991,555),(1005,555),(1028,553),(1044,544),(1058,543),(1070,547),(1095,551),(1120,554),(1150,555),(1180,553),(1205,549),(1255,541),(1288,535),(1300,533)],3.2)
# cuello y hombro
a=right(a,[(1318,595),(1328,604),(1341,616),(1356,627),(1370,627),(1381,625.5),(1407,621),(1429,617),(1451,613.5),(1471,612)],2.8)
a=right(a,[(1472,614),(1474,622),(1477,633),(1492,652),(1518,678),(1541,700),(1567,723),(1589,739),(1610,752)],2.8)
rows=np.arange(1612,1919);e=np.array([np.argmax(a[r,500:]<.5)+500 for r in rows]);e=np.where(e<=500,W,e);ok=e<W;c=np.polyfit(rows[ok]-1750,e[ok],3)
for _ in range(4):
    rs=e-np.polyval(c,rows-1750);g=ok&(np.abs(rs)<3);c=np.polyfit(rows[g]-1750,e[g],3)
E=np.polyval(c,R-1750);E=E+(752-E[1611])*np.exp(-np.clip(R-1611,0,None)/40.);w=(R>=1611)[:,None];k=np.clip((E[:,None]+1.4-x)/2.8,0,1);a=np.where(w,np.where(x>E[:,None]-60,k,a),a)
# coronilla sin el bulto de la cinta roja
cols=np.r_[8:84,140:330];t=np.array([np.argmax(a[600:900,c_]>.5)+600 for c_ in cols]);c=np.polyfit((cols-160)/160,t,4);T=np.polyval(c,(np.arange(W)-160)/160)[None]
m=np.clip((330-x)/60,0,1);k=np.clip((y-T+2.5)/7,0,1);band=np.abs(y-T)<40;a=np.where(band,a*(1-m)+k*m,np.where((y<T)&(x<330),a*(1-m),a))
# pelos sueltos: lo fino y claro del original que cae fuera del nucleo
o=cv2.imread('fr/full_16.png').astype(np.float32)/255;Y=o@np.array([.2,.6,.2],np.float32)
th=np.maximum(Y-cv2.morphologyEx(Y,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(13,13))),0);dt=cv2.distanceTransform((a<.5).astype(np.uint8),2,5)
zone=((y>748)&(y<992)&(x>470)&(x<626))|((y>=690)&(y<=748)&(x>496)&(x<626))
s=np.clip((th-.035)/.22,0,1)*np.exp(-(dt/34)**2)*G(zone,2)*(a<.98);s=np.clip(s*1.25,0,1)
cv2.imwrite('fr/a_new.png',(np.clip(a,0,1)*255+.5).astype(np.uint8));np.save('fr/str.npy',s.astype(np.float32))
# borde con textura: borreguito en el cuello, pelo corto en la coronilla
rng=np.random.default_rng(9);n1=G(rng.normal(0,1,(H,W)),1.0);n1/=n1.std()
n2=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=.8,sigmaY=4.5);n2=cv2.warpAffine(n2,np.float32([[1,-.55,.55*720],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT);n2/=n2.std()
def tex(a,n,w,s,amp,gain):
    e_=np.clip((G(a,s)-.5+n*amp)*gain+.5,0,1);return a*(1-w)+G(e_,.6)*w
wc=G(((y>1290)&(y<1474)&(x>528)&(x<650)).astype(np.float32),5);wt=G(((y>640)&(y<800)&(x<400)).astype(np.float32),18)
a=tex(a,n1,wc,2.6,.17,2.2);a=tex(a,n2,wt,4.2,.17,2.0)
cv2.imwrite('fr/a_new.png',(np.clip(a,0,1)*255+.5).astype(np.uint8))

import cv2,numpy as np,onnxruntime as o
W,H=1080,1920;G=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s)
s=o.InferenceSession('mod/da.onnx');im=cv2.imread('fr/full_16.png');base=np.load('fr/me_d.npy').astype(np.float32)
def dep(c):
    x=cv2.resize(c,(518,518),interpolation=2)[:,:,::-1].astype(np.float32)/255;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    return cv2.resize(s.run(None,{s.get_inputs()[0].name:x})[0].squeeze(),(c.shape[1],c.shape[0]),interpolation=2)
a=cv2.imread('fr/a_new.png',0)/255.;num=np.zeros((H,W),np.float32);den=num+1e-4
for x0,y0,n in((0,620,520),(130,800,520),(60,950,560),(0,1150,620),(300,1200,620),(460,1300,620),(200,640,520)):
    x1,y1=min(x0+n,W),min(y0+n,H);d=dep(im[y0:y1,x0:x1]);b=base[y0:y1,x0:x1];m=a[y0:y1,x0:x1]>.9
    A=np.c_[d[m],np.ones(m.sum())];k=np.linalg.lstsq(A,b[m],rcond=None)[0];d=d*k[0]+k[1]
    yy,xx=np.mgrid[0:y1-y0,0:x1-x0];w=np.clip(np.minimum.reduce([xx+(1e3 if x0==0 else 0),yy,x1-x0-xx,y1-y0-yy+(1e3 if y1==H else 0)])/120.,0,1)
    num[y0:y1,x0:x1]+=d*w;den[y0:y1,x0:x1]+=w
f=num/den;w=np.clip(den,0,1);f=f*w+base*(1-w);f=base+(f-base);np.save('fr/me_d2.npy',f)
# luminancia lineal de escena, sin mapa de tonos
E=np.fromfile('fr/hlg.raw',np.uint16).reshape(-1,H,W,3)[15].astype(np.float32)/65535
L=np.where(E<=.5,E*E/3,(np.exp((E-.55991073)/.17883277)+.28466892)/12);np.save('fr/scene.npy',L.astype(np.float32))
Y=L@np.array([.2627,.678,.0593],np.float32);print('recortado',(E[a>.9].max(1)>.99).mean(),np.percentile(Y[a>.9],[5,50,95,99.9]))
v=lambda q:cv2.resize((np.clip(q,0,1)*(a>.5)*255).astype(np.uint8)[620:],(540,650))
g=f-G(f,40);cv2.imwrite('prev/n.jpg',np.hstack([v(f),v(g*4+.5),v((Y/.5)**.45),v(np.log(np.maximum(Y,1e-4)/np.maximum(G(Y,45),1e-4))*.5+.5)]))

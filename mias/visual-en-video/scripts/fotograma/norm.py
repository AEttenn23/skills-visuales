import cv2,numpy as np,onnxruntime as o
s=o.InferenceSession('mod/da.onnx');im=cv2.imread('fr/full_16.png')
x=cv2.resize(im,(518,518),interpolation=3)[:,:,::-1].astype(np.float32)/255;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze();d=cv2.resize(d,(1080,1920),interpolation=cv2.INTER_CUBIC)
a=cv2.imread('fr/a_16.png',0);m=(a>128).astype(np.uint8)
v=d[m>0];d=(d-np.percentile(v,2))/(np.percentile(v,98)-np.percentile(v,2));d=np.clip(d,-.5,1.3)
np.save('fr/me_d.npy',d);cv2.imwrite('prev/d.jpg',cv2.resize((np.clip(d,0,1)*m*255).astype(np.uint8),(540,960)))

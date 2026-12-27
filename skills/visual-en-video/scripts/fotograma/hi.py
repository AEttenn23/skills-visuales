import numpy as np,cv2,onnxruntime as o
from sdr import *
raw=np.fromfile('fr/hlg.raw',np.uint16).reshape(-1,H,W,3);s=o.InferenceSession('mod/rvm.onnx');A=[]
seq=[sdr(raw[k].astype(np.float32)/65535,.62).astype(np.float32) for k in range(9,16)]
for y0,y1,x0,x1,dr in((0,1920,0,1080,.6),(560,1200,0,720,.9),(560,1200,0,720,.5)):
    r=[np.zeros((1,1,1,1),np.float32)]*4
    for q in seq[:1]*3+seq:
        fg,a,*r=s.run(None,dict(src=q[y0:y1,x0:x1].transpose(2,0,1)[None].copy(),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([dr],np.float32)))
    z=np.zeros((H,W),np.float32);z[y0:y1,x0:x1]=a[0,0];A.append(z)
i=o.InferenceSession('mod/u2h.onnx');c=seq[-1][560:1360,0:800];x=(cv2.resize(c,(1024,1024))-.5).transpose(2,0,1)[None].astype(np.float32)
p=i.run(None,{i.get_inputs()[0].name:x})[0].squeeze();p=(p-p.min())/(p.max()-p.min());z=np.zeros((H,W),np.float32);z[560:1360,0:800]=cv2.resize(p,(800,800));A.append(z)
np.save('fr/hi.npy',np.stack(A))
I=seq[-1][...,::-1];T=[cv2.resize((np.clip(I[620:1020,0:660]*1.3,0,1)*255).astype(np.uint8),(990,600),interpolation=2)]
for z in A:
    m=z[620:1020,0:660,None];T.append(cv2.resize(((I[620:1020,0:660]*m+(1-m)*np.array([.1,.75,.1]))*255).astype(np.uint8),(990,600),interpolation=2))
T.append(np.zeros_like(T[0]));cv2.imwrite('prev/h.jpg',np.vstack([np.hstack(T[i:i+2]) for i in(0,2,4)]))

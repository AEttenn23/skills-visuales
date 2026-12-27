import sys;sys.path.insert(0,'/home/claude')
import numpy as np,cv2,onnxruntime as o,time
from sdr import sdr
W,H=1080,1920;raw=np.memmap('/home/claude/vid/hlg.raw',np.uint16,'r').reshape(-1,H,W,3);N=len(raw);print(N)
s=o.InferenceSession('/home/claude/mod/rvm.onnx');r=[np.zeros((1,1,1,1),np.float32)]*4;t=time.time()
for k in list(range(4))[::-1]+list(range(N)):
    q=sdr(raw[k].astype(np.float32)/65535,.62).astype(np.float32)
    fg,a,*r=s.run(None,dict(src=q.transpose(2,0,1)[None],r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.45],np.float32)))
    n=k+20;cv2.imwrite(f'/home/claude/vid/src/{n:03d}.png',(q[...,::-1]*255+.5).clip(0,255).astype(np.uint8),[16,1]);cv2.imwrite(f'/home/claude/vid/al/{n:03d}.png',(a[0,0]*255).astype(np.uint8),[16,1])
print('t',time.time()-t)

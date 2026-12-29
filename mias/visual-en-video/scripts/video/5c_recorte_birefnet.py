import os;OD=os.environ.get('OD','vid/bm')
import onnxruntime as o,numpy as np,cv2,time,sys,os
so=o.SessionOptions();so.enable_cpu_mem_arena=False;so.enable_mem_reuse=True;so.execution_mode=o.ExecutionMode.ORT_SEQUENTIAL;so.intra_op_num_threads=2;s=o.InferenceSession(os.environ.get('MD','mod/bm.onnx'),so);n=s.get_inputs()[0].name
os.makedirs(OD,exist_ok=True);C=np.load('vid/pre.npz')['C']
def run(i):
    q=cv2.cvtColor(cv2.resize(i,(1024,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype(np.float32)/255;q=(q-[.485,.456,.406])/[.229,.224,.225];a=s.run(None,{n:q.transpose(2,0,1)[None].astype(np.float32)})[-1][0,0];a=a if a.min()>=0 and a.max()<=1 else 1/(1+np.exp(-a));return cv2.resize(a.astype(np.float32),(i.shape[1],i.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
for t in [int(q) for q in sys.argv[1].split(',') if q] if ',' in sys.argv[1] else range(*[int(q) for q in sys.argv[1:4]]):
    if os.path.exists(OD+f'/{t:03d}.png'):continue
    z=time.time();i=cv2.imread(f'vid/bh/s{t:03d}.png');cy=C[min(max(t-26,0),55)][1];y0=int(np.clip(cy-650,0,840));a=np.zeros((1920,1080),np.float32);w=np.zeros((1920,1),np.float32)
    for y in(y0,):
        b=run(i[y:y+1080]);r=np.ones((1080,1),np.float32);r[:120,0]=np.linspace(.001,1,120) if y>0 else 1;r[-120:,0]=np.linspace(1,.001,120) if y<840 else 1;a[y:y+1080]+=b*r;w[y:y+1080]+=r
    cv2.imwrite(OD+f'/{t:03d}.png',(a/np.maximum(w,1e-3)*255).astype(np.uint8));print(t,round(time.time()-z,1),flush=True)

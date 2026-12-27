import numpy as np,cv2,onnxruntime as o,time,sys
W,H=1080,1920;so=o.SessionOptions();so.intra_op_num_threads=2
I=o.InferenceSession('mod/u2h.onnx',so);P=o.InferenceSession('mod/parse.onnx',so);D=o.InferenceSession('mod/da.onnx',so)
if len(sys.argv)>3:print([(q.name,q.shape) for q in P.get_inputs()],[(q.name,q.shape) for q in P.get_outputs()])
mu,sd=np.array([.485,.456,.406],np.float32),np.array([.229,.224,.225],np.float32)
for n in range(int(sys.argv[1]),int(sys.argv[2])):
    t=time.time();im=cv2.imread(f'vid/src/{n:03d}.png')[:,:,::-1].astype(np.float32)/255;r=cv2.imread(f'vid/al/{n:03d}.png',0).astype(np.float32)/255
    rows=np.where((r>.5).sum(1)>25)[0];top=max(0,rows[0]-90);S=1080;top=min(top,H-S);c=im[top:top+S]
    x=(cv2.resize(c,(1024,1024),interpolation=3)-.5).transpose(2,0,1)[None];p=I.run(None,{I.get_inputs()[0].name:x})[0].squeeze();p=(p-p.min())/(p.max()-p.min());z=np.zeros((H,W),np.float32);z[top:top+S]=cv2.resize(p,(S,S));t1=time.time()
    x=((cv2.resize(c,(512,512),interpolation=3)-mu)/sd).transpose(2,0,1)[None].astype(np.float32);q=P.run(None,{P.get_inputs()[0].name:x})[0][0];q=np.exp(q-q.max(0));q/=q.sum(0)
    G=[[1,2,3,4,5,6,10,11,12,13],[7,8,9,14],[17,18],[15,16]];M=np.zeros((H,W,4),np.uint8)
    for k,g in enumerate(G):M[top:top+S,:,k]=(cv2.resize(q[g].sum(0),(S,S))*255).clip(0,255)
    t2=time.time();x=((cv2.resize(im,(518,518),interpolation=3)-mu)/sd).transpose(2,0,1)[None].astype(np.float32);d=D.run(None,{D.get_inputs()[0].name:x})[0].squeeze()
    fr=im[top:top+S];x=((cv2.resize(fr,(518,518),interpolation=3)-mu)/sd).transpose(2,0,1)[None].astype(np.float32);d2=D.run(None,{D.get_inputs()[0].name:x})[0].squeeze()
    np.savez(f'vid/dep/{n:03d}.npz',d=d.astype(np.float16),d2=d2.astype(np.float16),top=top);cv2.imwrite(f'vid/parse/{n:03d}.png',M,[16,1]);cv2.imwrite(f'vid/al/i{n:03d}.png',(z*255).astype(np.uint8),[16,1])
    print(n,round(t1-t,1),round(t2-t1,1),round(time.time()-t2,1),flush=True)

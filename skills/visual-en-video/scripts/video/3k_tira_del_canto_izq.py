import numpy as np,cv2,sys
z=np.load('vid/pose12.npz');F={int(f):i for i,f in enumerate(z['f'])};A=np.array([1,1,-1.]);AL=np.memmap('vid/all.raw',np.uint16,'r').reshape(-1,1920,1080,3);q=[]
OB={}
for t in range(27,44):
    a,b=z['LP'];d=(b-a)/(b[1]-a[1]);P=np.array([a+d*(v-a[1]) for v in(-1.1,1.)]);p=P*A@z['R'][F[t]].T+z['t'][F[t]];p=p[:,:2]/p[:,2:]*1500+[540,960];y=np.arange(0,640);x=p[0,0]+(y-p[0,1])/(p[1,1]-p[0,1])*(p[1,0]-p[0,0]);o=np.arange(-50,90)
    im=np.asarray(AL[t],np.float32)/65535;s=cv2.remap(im,np.float32(x[:,None]+o[None]),np.float32(np.repeat(y[:,None],140,1)),1)[...,::-1];OB[t]=x
    s=np.clip(s*255*1.15,0,255).astype(np.uint8);s=cv2.resize(s,(138,560));s=cv2.copyMakeBorder(s,24,0,0,4,cv2.BORDER_CONSTANT);cv2.putText(s,str(t),(4,18),0,.6,(0,255,0),2)
    for k in(0,20,40,60):cv2.line(s,(int((k+50)*138/140),24),(int((k+50)*138/140),24+(560 if k==0 and 0 else 14)),(0,255,255),1)
    q.append(s)
cv2.imwrite('vid/test/t.jpg',np.hstack(q))
if len(sys.argv)>1:
    M={27:[(88,170)],28:[(98,215)],29:[(84,270)],30:[(64,350)],31:[(64,430)],32:[(58,150),(62,490)],33:[(60,195),(60,540)],34:[(34,150),(36,575)],35:[(50,100),(47,580)],36:[(60,100),(66,575)],37:[(45,100),(49,560)],38:[(44,100),(49,560)],39:[(38,100),(43,560)],40:[(48,100),(51,560)],41:[(41,150),(47,560)],42:[(50,230),(53,560)],43:[(47,350),(47,570)]}
    CI={33:(60,178),34:(34,228),35:(48,285),36:(60,318),37:(44,332),38:(43,335),39:(38,340),40:(47,350),41:(40,353),42:(51,381)}
    g=lambda t,p:(float(np.interp((p[1]-24)*640/560,np.arange(640),OB[t])+p[0]*140/138-50),(p[1]-24)*640/560)
    L_={};
    for t,m in M.items():
        if len(m)==1:
            x,y=g(t,m[0]);s=(OB[t][-1]-OB[t][0])/639;L_[t]=(x-60*s,y-60,x+60*s,y+60)
        else:a,b=g(t,m[0]),g(t,m[1]);L_[t]=(*a,*b)
    np.save('vid/pilar.npy',dict(L=L_,C={t:g(t,p) for t,p in CI.items()}),allow_pickle=True)

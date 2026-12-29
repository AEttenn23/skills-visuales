import cv2,numpy as np,sys
S=320;U=np.arange(-1.5,.55,1/S);V=np.arange(-.45,1.35,1/S);A=np.array([1,1,-1.]);gu,gv=np.meshgrid(U,V);X=np.stack([gu,gv,np.full_like(gu,-1.38)],-1)
def rect(Z,F,t,img,al):
    p=X@Z['R'][F[t]].T+Z['t'][F[t]];z=p[...,2];m=(z>.12);z=np.where(m,z,1);x=(p[...,0]/z*1500+540).astype(np.float32);y=(p[...,1]/z*1500+960).astype(np.float32);m&=(x>2)&(x<1077)&(y>2)&(y<1917);r=cv2.remap(img,x,y,cv2.INTER_LINEAR);a=cv2.remap(al,x,y,cv2.INTER_LINEAR);return r,(m&(a<8)).astype(np.uint8)
if __name__=='__main__':
    Z=np.load(sys.argv[1]);F={int(f):i for i,f in enumerate(Z['f'])};q=[]
    for t in range(24,44):
        r,m=rect(Z,F,t,cv2.imread(f'vid/src/{t:03d}.png'),cv2.dilate(cv2.imread(f'vid/al/{t:03d}.png',0),np.ones((15,15))));r=r*m[...,None];r=cv2.resize(r,(255,224));cv2.putText(r,str(t),(4,18),0,.5,(0,255,0),1)
        for x in(64,128,191):cv2.line(r,(x,0),(x,224),(255,0,255),1)
        for y in(56,112,168):cv2.line(r,(0,y),(255,y),(255,0,255),1)
        q.append(r)
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(q[:10]),np.hstack(q[10:])]))

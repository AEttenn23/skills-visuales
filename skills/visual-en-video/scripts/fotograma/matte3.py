import cv2,numpy as np
from scipy.interpolate import PchipInterpolator as PI
H,W=1920,1080;G=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s);y,x=np.mgrid[0:H,0:W].astype(np.float32)
old=cv2.imread('fr/a_new.png',0).astype(np.float32)/255;m=np.load('fr/hi.npy')[3];m=np.clip((m-.10)/.80,0,1)
p=np.array([(-40,800),(0,771),(33,727),(67,698),(107,683),(153,676),(200,672),(253,680),(313,692),(373,703),(427,721),(467,743),(500,767),(533,797),(560,830)],float)
T=PI(p[:,0],p[:,1])(np.clip(np.arange(W),-40,560))[None].astype(np.float32)
nz=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=2.2,sigmaY=7);nz=cv2.warpAffine(nz/nz.std(),np.float32([[1,-.9,.9*690],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
m=np.where(x<520,m*np.clip((y-(T-7)-.5*nz)/7,0,1),m);m=np.where((y>T+16)&(x<500),1,m)
m[(x>640)]=0
w=np.clip((985-y)/22,0,1)*np.clip((650-x)/20,0,1);a=np.where(y<985,m*w+old*(1-w),old);a=np.where((y<640),0,a)
e=(x<330)&(y<800);q=G(a,1.6);a=np.where(e,np.clip((q-.5)*1.7+.5,0,1),a)
cv2.imwrite('fr/a_n2.png',(np.clip(a,0,1)*255+.5).astype(np.uint8))

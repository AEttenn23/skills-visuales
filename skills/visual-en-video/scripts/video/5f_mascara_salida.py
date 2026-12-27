import cv2,numpy as np,os,sys
C=np.load('vid/pre.npz')['C'];Y0=np.load('vid/y0.npy',allow_pickle=True).item();D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);B={};S={}
def bm(t):
    if t in B:return B[t]
    p=f'vid/bn/{t:03d}.png'
    if not os.path.exists(p):return None
    b=np.clip((cv2.imread(p,0).astype(np.float32)/255-.04)/.92,0,1);q=f'vid/m2/{t:03d}.png';m=cv2.imread(q if os.path.exists(q) else f'vid/al/{t:03d}.png',0).astype(np.float32)/255;y0=Y0[t] if t in Y0 else int(np.clip(C[min(max(t-26,0),55)][1]-650,0,840));w=np.clip((y0+1070-yy)/90,0,1) if y0<840 else np.ones((1920,1080),np.float32);a=b*w+m*(1-w)
    a=np.maximum(a,cv2.erode((a>.6).astype(np.float32),np.ones((25,25))));n,l,st,_=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8));k=1+np.argmax(st[1:,4]);a=a*cv2.GaussianBlur(cv2.dilate((l==k).astype(np.float32),np.ones((45,45))),(0,0),4);B[t]=a;S[t]=cv2.resize(cv2.cvtColor(cv2.imread(f'vid/bh/s{t:03d}.png'),cv2.COLOR_BGR2GRAY),(540,960));return a
for t in range(81,120):
    a=bm(t)
    if a is None or (os.path.exists(f'vid/m4/{t:03d}.png') and '-r' not in sys.argv):continue
    P=[a]
    for q in(t-1,t+1):
        if 26<=q<120 and bm(q) is not None:
            f=cv2.resize(D.calc(S[t],S[q],None),(1080,1920))*2;P.append(cv2.remap(B[q],xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    if len(P)<3 and t not in(26,119) and '-f' not in sys.argv:continue
    s=np.sort(np.stack(P),0)[len(P)//2] if len(P)==3 else P[0];df=cv2.dilate((P[0]-s>.22).astype(np.float32),np.ones((9,9)));o=np.where(df>0,s,.5*P[0]+.5*s);cv2.imwrite(f'vid/m4/{t:03d}.png',(o*255).astype(np.uint8));B.pop(t-3,None);S.pop(t-3,None);print(t,end=' ')

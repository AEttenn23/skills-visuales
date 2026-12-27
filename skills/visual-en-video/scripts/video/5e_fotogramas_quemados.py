# fotogramas tapando el tubo: mascara del vecino llevada con el movimiento de la cabeza
import cv2,numpy as np
g=lambda t:cv2.cvtColor(cv2.imread(f'vid/bh/s{t:03d}.png'),cv2.COLOR_BGR2GRAY)
for a,b in((41,42),(44,43)):
    A=cv2.imread(f'vid/bn/{a:03d}.png',0);m=cv2.erode((A>240).astype(np.uint8),np.ones((41,41)));p=cv2.goodFeaturesToTrack(g(a),500,.004,10,mask=m*255);q,s,_=cv2.calcOpticalFlowPyrLK(g(a),g(b),p,None,winSize=(41,41),maxLevel=5);r,s2,_=cv2.calcOpticalFlowPyrLK(g(b),g(a),q,None,winSize=(41,41),maxLevel=5);ok=(s[:,0]>0)&(np.linalg.norm((r-p)[:,0],axis=1)<1.5)
    M,i=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=5);print(a,b,ok.sum(),int(i.sum()),M.round(3).tolist());w=cv2.warpAffine(A,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);cv2.imwrite(f'vid/bn/{b:03d}.png',cv2.GaussianBlur(w,(0,0),2.5 if b==43 else 1.))

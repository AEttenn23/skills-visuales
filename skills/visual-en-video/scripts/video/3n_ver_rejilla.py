import numpy as np,cv2,sys
z=np.load(sys.argv[1]);F={int(f):i for i,f in enumerate(z['f'])}
def pj(t,P):p=np.array(P,float)*[1,1,-1]@z['R'][F[t]].T+z['t'][F[t]];return p[:,:2]/np.maximum(p[:,2:],.05)*1500+[540,960],p[:,2]
def dib(t):
    i=cv2.imread(f'vid/bh/s{t:03d}.png') ;i=np.clip(i*1.3,0,255).astype(np.uint8)
    def L(a,b,c,w=4):
        n=np.linspace(0,1,40)[:,None];p,d=pj(t,np.array(a)*(1-n)+np.array(b)*n)
        for k in range(39):
            if d[k]>.15 and d[k+1]>.15 and np.abs(p[k:k+2]).max()<6000:cv2.line(i,tuple(int(q) for q in p[k]),tuple(int(q) for q in p[k+1]),c,w,cv2.LINE_AA)
    for v in(-.6,-.4,-.2,0):L((-.4,v,1.38),(.326,v,1.38),(0,255,0),2)
    for u in(-.2,.0,.2):L((u,-1,1.38),(u,1.5,1.38),(0,255,0),2)
    for n,c,lo,hi in(('P',(0,255,0),-1.2,2.2),('S',(255,255,0),0,3.3),('J',(255,0,255),-.4,2.2),('T',(0,128,255),-1,1)):
        a,b=np.array(z['L'][list(z['nl']).index(n)])*[1,1,-1];k=0 if n=='S' else 1;f=lambda q:a+(b-a)*(q-a[k])/(b[k]-a[k]);L(f(lo),f(hi),c,5)
    for u in np.arange(.6,3.3,.4):L((u,0,0),(u,0,1.38),(0,160,255),2)
    L((-.36,0,0),(3.4,0,0),(0,160,255),3);cv2.putText(i,str(t),(840,1880),0,3,(255,255,255),6);return cv2.resize(i,(300,533),interpolation=cv2.INTER_AREA)
a=eval(sys.argv[2]);q=[dib(t) for t in a];cv2.imwrite('vid/test/g.jpg',np.vstack([np.hstack(q[i:i+8]) for i in range(0,len(q),8)]))

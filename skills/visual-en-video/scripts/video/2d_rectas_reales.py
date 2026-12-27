import cv2,numpy as np
AL=np.memmap('vid/all.raw',np.uint16,'r').reshape(-1,1920,1080,3);PX={}
def im(t):
    if t not in PX:PX[t]=cv2.GaussianBlur(np.asarray(AL[t],np.float32)/65535,(0,0),2.)
    return PX[t]
def al(t):return cv2.dilate(cv2.imread(f'vid/m4/{t:03d}.png',0),np.ones((31,31)))
def busca(t,p,q,w,modo,r=44):      # p,q extremos; w semiancho; 'cresta' = banda clara, 'canto' = escalon
    I=im(t).max(2);m=al(t);p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p);n=np.array([d[1],-d[0]]);n=n if n[0]>0 else -n;k=np.linspace(0,1,90)[:,None];B=p*(1-k)+q*k;os_=np.arange(-r-3*w,r+3*w+1)
    X=B[:,None]+os_[None,:,None]*n;Q=cv2.remap(I,np.float32(X[...,0]),np.float32(X[...,1]),1,borderMode=cv2.BORDER_CONSTANT,borderValue=-9);A=cv2.remap(m,np.float32(X[...,0]),np.float32(X[...,1]),1,borderMode=cv2.BORDER_CONSTANT,borderValue=255);ok=(A<8)&(Q>-1)
    c=os_.size//2;best=(-9,0,0,None)
    if modo=='cresta':
        Re=lambda j:Q[np.arange(90),j]-.5*(Q[np.arange(90),j-2*w]+Q[np.arange(90),j+2*w])
    else:Re=lambda j:Q[np.arange(90),j-w]-Q[np.arange(90),j+w]
    for st,sp in((3,None),(1,4),(.34,1.4)):
        a0,b0=best[1],best[2];R_=np.arange(-r,r+.1,st) if sp is None else np.arange(-sp,sp+.01,st)
        for a in R_+(a0 if sp else 0):
            for b in R_+(b0 if sp else 0):
                if abs(a-b)>40:continue
                o=a*(1-k[:,0])+b*k[:,0];j=np.floor(o).astype(int);f=o-j;j=np.clip(j+c,2*w,os_.size-2*w-2);v=ok[np.arange(90),j-2*w if modo=='cresta' else j-w]&ok[np.arange(90),j+2*w if modo=='cresta' else j+w]
                if v.sum()<14:continue
                z=np.clip(Re(j)*(1-f)+Re(j+1)*f,-.1,.35);s=z[v].mean()*min(1,v.sum()/30)**.25-.0004*(abs(a)+abs(b))*.5
                if s>best[0]:best=(s,a,b,v)
    if best[0]<.03:return None
    v=k[:,0][best[3]];P=lambda u:(p*(1-u)+q*u)+n*(best[1]*(1-u)+best[2]*u);return (*P(v.min()),*P(v.max()),best[0])
def tray(KF):
    ks=sorted(KF);return lambda t:np.array([[np.interp(t,ks,[KF[a][i][j] for a in ks]) for j in(0,1)] for i in(0,1)])
A_={88:((872,0),(625,560)),90:((838,0),(622,596)),96:((715,0),(462,875)),100:((663,130),(428,931)),104:((633,465),(454,1061))}
B_={88:((760,1090),(1080,1190)),90:((745,1136),(1080,1240)),94:((670,1192),(1080,1322)),98:((689,1322),(1080,1452)),102:((726,1583),(931,1694))}
T_={36:((840,0),(1075,1500)),37:((756,0),(1050,1918)),39:((633,0),(950,1918)),41:((465,0),(790,1918)),43:((339,0),(465,782)),45:((242,0),(346,745)),47:((119,0),(235,708)),48:((85,0),(190,650))}
H=np.load('vid/hueco2.npy',allow_pickle=True).item();O={}
if __name__=='__main__':
    for nm,KF,w,md,ran in(('A',A_,9,'cresta',range(86,106)),('B',B_,12,'cresta',range(86,103)),('T',T_,26,'cresta',range(35,49))):
        f=tray(KF);prev=np.zeros(2)
        for t in ran:
            r=busca(t,*f(t),w if nm!='T' else int(np.interp(t,[36,41,48],[58,46,28])),md,60 if nm=='T' else 44)
            if r is not None:O[(nm,t)]=r
    for t in range(84,113):
        (ja,jb),(sa,sb),_=H[t];yq=(sa+sb*ja)/(1-sb*jb);y0,y1=max(yq,0)+15,min(max(yq,0)+700,1880);r=busca(t,(ja+jb*y0,y0),(ja+jb*y1,y1),7,'canto',14)
        if r is not None:O[('J',t)]=r
        x1=min(ja+jb*yq-10,1060) if yq>0 else min(-sa/sb-10,1060);x0=max(5,(1900-sa)/sb);O[('S',t)]=(x0,sa+sb*x0,x1,sa+sb*x1,.05)
    import sys;sys.argv=['x','0','0','1']
    np.save('vid/lineas.npy',O,allow_pickle=True);print({n:{t:round(float(v[4]),2) for (m,t),v in O.items() if m==n} for n in 'ABTJ'})
    q=[]
    C=dict(A=(0,255,0),B=(255,255,0),T=(0,128,255),J=(255,0,255),S=(0,255,255))
    for t in list(range(35,49,2))+[88]+list(range(90,106,2)):
        i=cv2.imread(f'vid/bh/s{t:03d}.png')
        for (n,u),v in O.items():
            if u==t:cv2.line(i,(int(v[0]),int(v[1])),(int(v[2]),int(v[3])),C[n],4)
        cv2.putText(i,str(t),(800,90),0,3,(0,255,0),6);q.append(cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA))
    cv2.imwrite('vid/test/l.jpg',np.vstack([np.hstack(q[:8]),np.hstack(q[8:16])]))

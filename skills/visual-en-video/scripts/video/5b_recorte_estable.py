import cv2,numpy as np
W,H=1080,1920;G=lambda x,s:cv2.GaussianBlur(np.asarray(x,np.float32),(0,0),s)
ker=lambda q:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(q)|1,)*2);PR=np.load('vid/pre.npz');off=PR['C']-PR['C'][75-26]
rd=lambda p:cv2.imread(p,-1).astype(np.float32)/255
y0,x0=np.mgrid[0:H,0:W].astype(np.float32);sm=lambda v,p,q:(lambda t:t*t*(3-2*t))(np.clip((v-p)/(q-p),0,1))
A={};P={};S={}
for t in range(26,82):
    r=rd(f'vid/al/{t:03d}.png');zi=rd(f'vid/al/i{t:03d}.png');pm=cv2.resize(rd(f'vid/parse/{t:03d}.png'),(W,H));y=y0-off[t-26][1]
    pm[...,1]=np.maximum(pm[...,1],pm[...,2]*np.clip((1230-y)/60,0,1))
    rc=np.clip((r-.32)/.58,0,1);zc=np.clip((zi-.12)/.76,0,1);hd=np.clip(G(cv2.dilate(((pm[...,1]>.35)&(r>.4)).astype(np.float32),ker(55)),10),0,1)*np.clip((1180-y)/60,0,1);core=cv2.erode((r>.85).astype(np.float32),ker(27))
    al=hd*np.maximum(np.minimum(zc,cv2.dilate(r,ker(17))),core)+(1-hd)*rc
    # solo la pieza principal: fuera islas sueltas
    n,l,st,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8));k=1+np.argmax(st[1:,4]);al=al*G(cv2.dilate((l==k).astype(np.float32),ker(9)),2)
    A[t]=np.clip(al,0,1).astype(np.float32);P[t]=(pm*255).astype(np.uint8);S[t]=cv2.resize(cv2.cvtColor(cv2.imread(f'vid/src/{t:03d}.png'),cv2.COLOR_BGR2GRAY),(540,960),interpolation=cv2.INTER_AREA);cv2.imwrite(f'vid/m1/{t:03d}.png',(A[t]*255).astype(np.uint8))
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
for t in range(27,82):
    a=[A[t]];p=[P[t]]
    for d in(-2,-1,1,2):
        q=t+d
        if q not in A:continue
        # flujo solo sobre la persona: el fondo se mueve distinto
        w=lambda k:(S[k]*(.25+.75*cv2.resize(cv2.dilate(A[k],ker(41)),(540,960)))).astype(np.uint8)
        f=cv2.resize(D.calc(w(t),w(q),None),(W,H))*2;m=(x0+f[...,0],y0+f[...,1]);a.append(cv2.remap(A[q],*m,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE));p.append(cv2.remap(P[q],*m,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    s=np.sort(np.stack(a),0);k=len(a)//2;al=s[k-1:k+2].mean(0) if len(a)>=3 else s.mean(0)
    pq=np.sort(np.stack(p),0);k=len(p)//2;pq=pq[max(k-1,0):k+2].mean(0).astype(np.uint8)
    cv2.imwrite(f'vid/m2/{t:03d}.png',(al*255).astype(np.uint8));cv2.imwrite(f'vid/m2/p{t:03d}.png',pq,[16,1])
rows=[]
for a in(30,40,50,60,70):
    r=[]
    for t in range(a,a+10,2):
        for q in('m1','m2'):
            m=cv2.imread(f'vid/{q}/{t:03d}.png',0)[...,None]/255.;c=cv2.imread(f'vid/src/{t:03d}.png')*m+np.array([90,200,60])*(1-m);cy=int(off[t-26][1]);r.append(cv2.resize(c[580+cy//1:1380+cy,:760].astype(np.uint8),(228,240),interpolation=cv2.INTER_AREA))
    rows.append(np.hstack(r))
cv2.imwrite('vid/test/m.jpg',np.vstack(rows));print('ok')

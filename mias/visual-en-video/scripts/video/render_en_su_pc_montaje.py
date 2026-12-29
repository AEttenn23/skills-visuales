import sys,os,time;sys.path.insert(0,'bb');sys.path.insert(0,'.');sys.path.append('../libs');cv2=__import__('cv2');cv2.setNumThreads(4)
from geo import *;import ctypes as ct
from scipy.ndimage import gaussian_filter1d as g1
SCL=float(os.environ.get('SCL','.6666667'));W,H=int(round(1080*SCL)),int(round(1920*SCL));S=2;OUT=os.environ.get('OUT','vid/out')
fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));F=ct.c_float;LR=ct.CDLL(os.path.abspath('lib/ras.dll'));LT=ct.CDLL(os.path.abspath('lib/tri.dll'));f4=np.float32
lin=lambda x:np.power(np.clip(x,0,None),2.2).astype(f4);enc=lambda x:np.power(np.clip(x,0,1),1/2.2)
G=lambda x,s:cv2.GaussianBlur(np.asarray(x,f4),(0,0),max(s*SCL,.3))
def rs(x,i=cv2.INTER_LINEAR):return cv2.resize(x,(W,H),interpolation=i)
def big(x,s,k=8):
    s=s*SCL;k=max(1,min(k,int(s/2)));q=cv2.resize(np.asarray(x,f4),(W//k,H//k),interpolation=cv2.INTER_AREA);p=int(3*s/k)+2;return cv2.resize(cv2.GaussianBlur(cv2.copyMakeBorder(q,p,p,p,p,cv2.BORDER_REPLICATE),(0,0),s/k)[p:-p,p:-p],(W,H),interpolation=cv2.INTER_CUBIC)
sm_=lambda v,p,q:np.clip((v-p)/(q-p),0,1)**2*(3-2*np.clip((v-p)/(q-p),0,1))
Yp,Xp=np.mgrid[0:H,0:W].astype(f4);x0,y0=(Xp+.5)/SCL,(Yp+.5)/SCL
PZ=np.load('vid/pose12.npz');PF={int(q):i for i,q in enumerate(PZ['f'])};A=np.diag([1,1,-1.]);MW,BW,E0=PZ['M'],PZ['b'],float(PZ['E0']);nuevo=lambda V:((np.asarray(V,float)*[1,1,-1])@MW.T+BW)*[1,1,-1]
def rec_(L,k,j):      # recta real medida: coordenada k en funcion de j
    a,b=PZ['L'+L];m=(b[k]-a[k])/(b[j]-a[j]);return lambda x:a[k]+m*(x-a[j])
uL,uR,vT=rec_('P',0,1),rec_('J',0,1),rec_('S',1,0)          # pilar, pared negra y filo del cartel
def pose(t):
    i=PF[t];return PZ['R'][i]@A,PZ['t'][i]          # X_cam=R*[u,v,e]+t
def canto(t,y):      # canto del pilar segun la misma camara que mueve la sala: van siempre juntos
    R,T=pose(t);q=np.stack([np.full(400,.328),np.linspace(-1.2,2.7,400),np.full(400,1.38)],1)@R.T+T;q=q[q[:,2]>.1];p=q[:,:2]/q[:,2:]*1500+[540,960];k=np.argsort(p[:,1]);return np.interp(y,p[k,1],p[k,0])
EV=np.load('snd/env2.npz');_f=np.where(np.arange(120)<44,.6,1.);BOM,CAJA,PLAT=[EV[q]*_f for q in('bom','caja','plat')];GOLPE=np.where(np.arange(120)>=53,np.exp(-(np.arange(120)-53)/3.2),0)
ON=np.interp(np.arange(120),[25,26,27,28,29,30,31,32,33,34],[0,0,1.55,.70,.50,1.10,.72,.95,.88,1.])          # las teles arrancan con el primer golpe, como un tubo
def proj(X,t):
    R,tt=pose(t);p=np.asarray(X)@R.T+tt;return np.stack([p[...,0]/p[...,2]*1500+540,p[...,1]/p[...,2]*1500+960],-1),p[...,2]
T0,T1=26,120;U0=float(os.environ.get('U0','-.36'));RIM=float(os.environ.get('RIM','0'));SOM=float(os.environ.get('SOM','.62'));MD={};HALO=float(os.environ.get('HALO','.35'));FR=list(range(T0,T1))
# ---------- pasada previa: posicion de la cara, escala de profundidad y k, suavizados en el tiempo
if not os.path.exists('vid/pre.npz'):
    C=[];P=[];V=[]
    for t in FR:
        m=cv2.imread(f'vid/parse/{t:03d}.png',-1)[::4,::4];r=cv2.imread(f'vid/al/{t:03d}.png',0)[::4,::4]/255.;w=m[...,0]/255.*r;yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]*4.;C.append([(w*xx).sum()/w.sum(),(w*yy).sum()/w.sum()])
        d=cv2.resize(np.load(f'vid/dep/{t:03d}.npz')['d'].astype(f4),(270,480));q=d[r>.9];P.append(np.percentile(q,[2,98]))
        E_=np.asarray(np.memmap('vid/hlg.raw',np.uint16,'r').reshape(-1,1920,1080,3)[t-20][::4,::4],f4)/65535;L_=np.where(E_<=.5,E_*E_/3,(np.exp((E_-.55991073)/.17883277)+.28466892)/12)@np.array([.2627,.678,.0593]);V.append(np.percentile(L_[r>.9],1.5))
    np.savez('vid/pre.npz',C=g1(np.array(C),1.2,axis=0),P=g1(np.array(P),2.,axis=0),V=g1(np.array(V),1.2))
PR=np.load('vid/pre2.npz');HU=np.load('vid/hueco2.npy',allow_pickle=True).item();off=PR['C']-PR['C'][75-T0]
# ---------- texturas de la sala (mismas semillas que el fotograma aprobado)
rng=np.random.default_rng(7);pitch=.0095;C_,R_=int(3.0/pitch),int(2.7/pitch);mm=35;g0=lambda x,s:cv2.GaussianBlur(np.asarray(x,f4),(0,0),s)
def tvs(nu,nv,sd,lit,dim):
    r_=np.random.default_rng(sd);r2=np.random.default_rng(sd+900);t=np.zeros((nv,nu,3),f4)+np.array([.012,.010,.020]);h_=np.zeros((nv,nu),f4);ph=np.zeros((nv,nu),f4);sc=np.zeros((nv,nu),f4);cu_=54;cv=42;v0=0
    while v0<nv:
        u0=-int(r_.integers(0,cu_))
        while u0<nu:
            w_=int(r_.choice([cu_,cu_,int(cu_*1.35),int(cu_*.75)]));a0,a1,b0,b1=max(u0,0),min(u0+w_,nu),v0,min(v0+cv,nv)
            if a1>a0:
                dep=float(r_.uniform(.0,.20));h_[b0:b1,a0:min(a1,nu)-1 if a1-a0>1 else a1]=dep;ph[b0:b1,a0:a1]=r2.random()
                y_,x_=np.mgrid[b0:b1,a0:a1].astype(f4);X=(x_-(u0+w_*.44))/(w_*.36);Y=(y_-(v0+cv*.5))/(cv*.38);rr=(np.abs(X)**4.5+np.abs(Y)**4.5)
                scr_=np.clip((1-rr)/.10,0,1);k_=r_.random();g=r_.uniform(.55,1.15) if k_<lit else (r_.uniform(.10,.25) if k_<lit+.25 else .012)
                body_=.5+.5*r_.random();t[b0:b1,a0:a1]=(np.array([.022,.018,.034])*body_);im_=(1.05-.35*np.clip(X*X+Y*Y,0,1))*(1+.10*np.sin(y_*1.9))*g
                if .012<g and r_.random()<.30:
                    im_=im_*(.35+1.1*r_.random((b1-b0,a1-a0)));s0=r_.integers(0,max(1,b1-b0-6));im_[s0:s0+5]*=2.2;sc[b0:b1,a0:a1]=scr_
                t[b0:b1,a0:a1]=t[b0:b1,a0:a1]*(1-scr_[...,None])+(im_*scr_)[...,None]*np.array([.030,.045,1.])
            u0+=w_
        v0+=cv
    red_=t[...,2];hz_=g0(red_,8)*.22+g0(red_,34)*.42;sm=g0(r_.normal(0,1,(nv,nu)),26);hz_*=np.clip(1+.6*sm/sm.std(),.15,2.2)
    t=t*1.25+hz_[...,None]*np.array([.05,.045,1.]);t[r_.random((nv,nu))<.0005]=0;t[::mm]*=.55;t[:,::mm]*=.55
    for _ in range(nv//40):
        q_=r_.integers(0,nv-4);t[q_:q_+r_.integers(1,4)]=np.roll(t[q_],r_.integers(8,50),0)
    return t*dim,h_,ph,sc
Rz=int(2.6/pitch);C2=int(.76/pitch)+1;I3=np.eye(3)
ROOM=[(np.array([U0,0,0]),I3[0],I3[1],I3[2],*tvs(C_,R_,21,.42,.62)),(np.array([U0,0,0]),I3[0],I3[2],I3[1],*tvs(C_,Rz,22,.45,.85)),(np.array([U0,2.7,0]),I3[0],I3[2],-I3[1],*tvs(C_,Rz,23,.2,.30)),(np.array([U0,0,0]),I3[2],I3[1],I3[0],*tvs(Rz,R_,24,.35,.55)),(np.array([2.64,0,0]),I3[0],I3[1],I3[2],*tvs(C2,R_,31,.42,.62)),(np.array([2.64,0,0]),I3[0],I3[2],I3[1],*tvs(C2,Rz,32,.97,1.0)),(np.array([2.64,2.7,0]),I3[0],I3[2],-I3[1],*tvs(C2,Rz,33,.2,.30)),(np.array([3.4,0,0]),I3[2],I3[1],-I3[0],*tvs(Rz,R_,34,.35,.55))]
def vivo(tx,ph,sc,t,sd):
    fl=1+.13*np.sin(2*np.pi*(t*.085+ph*7.3));hs=np.modf(np.sin(ph*917.+np.floor(t/2)*12.9)*43758.5)[0];fl=np.where(np.abs(hs)>.955,fl*.35,fl);r=np.random.default_rng(sd*1000+t)
    n=np.where(sc>.2,.45+1.1*r.random(tx.shape[:2]),1.);return tx*(fl*n)[...,None]
# ---------- polvo real de la escena y trozos con vida propia, en metros de la sala
B0=np.stack([u_,v_,n],1);dp=[np.load(f'bb/{q}.npz') for q in('Polvo','Polvo_B')];args=(-50,.74,1.42,1.72,.47)
DP=(place(np.concatenate([q['P'] for q in dp]).astype(float),*args)-O)@B0;DR=np.sqrt(np.concatenate([q['S'] for q in dp]))*.74;rd=np.random.default_rng(3);Dl=rd.gamma(1.6,.6,len(DP))[:,None];Dph=rd.uniform(0,6.28,(len(DP),3));DP=nuevo(DP);KC=(place(np.array([[0,0,1.]]),*args)[0]-O)@B0
rp=np.random.default_rng(31);NP=1500;pb=rp.uniform(T0-24,T1,NP);pl_=rp.uniform(12,30,NP);pv=rp.random(NP);psz=pitch*rp.choice([.35,.6,1,1.8],NP,p=[.5,.33,.14,.03])*.5;pel=rp.choice([1,1,2.5],(NP,1))
pd_=rp.normal(0,1,(NP,3))*[.010,.008,.007]+[0,.002,.017];pr1=rp.normal(size=(NP,3));pr1/=np.linalg.norm(pr1,axis=1,keepdims=True);pr2=np.cross(pr1,rp.normal(size=(NP,3)));pr2/=np.linalg.norm(pr2,axis=1,keepdims=True);psp=rp.uniform(-.25,.25,NP);pg=rp.uniform(.8,2.2,(NP,1))
VC={}
def verts(t):
    t=min(max(t,27),112)
    if t not in VC:
        p=f'vid/b7/p{t:03d}.npy';VC[t]=nuevo(np.load(p)).astype(f4) if os.path.exists(p) else None
    return VC[t]
TR=np.ascontiguousarray(np.load('vid/bb/topo.npz')['T'].astype(np.int32))
rs0=np.random.default_rng(44);SMK=[g0(np.pad(rs0.normal(0,1,(480,540)),160,'wrap'),s)[160:-160,160:-160] for s in(26,11)];SMK=[np.pad(q/q.std(),((0,1),(0,1)),'wrap').astype(f4) for q in SMK]
def smoke(cx,cy,t,a=1.,b=.5):
    o=0
    for q,w,par in((SMK[0],a,.6),(SMK[1],b,1.)):
        M=np.float32([[1/(8*SCL),0,150-cx*par/8+t*.25],[0,1/(8*SCL),120-cy*par/8-t*.15]]);o=o+w*cv2.remap(q,np.float32((Xp*M[0,0]+M[0,2])%540),np.float32((Yp*M[1,1]+M[1,2])%480),cv2.INTER_LINEAR)
    return o/np.hypot(a,b)
FD=np.random.default_rng(12);FDp=[(FD.uniform(0,1300,nn),FD.uniform(150,2000,nn),FD.uniform(r0,r1,nn),FD.uniform(.3,1,nn)*b,s,par) for nn,r0,r1,b,s,par in((150,1.,2.,.55,.9,1.0),(40,2.5,5.,.34,2.2,1.35),(8,8,14,.12,5.,1.8))]
KC=nuevo(np.array([1.62,.90,.42]));KT=lambda t:KC;hc0=np.array([845.,700.])
VP=float(os.environ.get('VP','.9'))
SAL=lambda t:float(sm_(t,91,113))     # salida a la calle
def dk(t):return 1-.80*float(sm_(t,-4,40))+.42*SAL(t)          # la calle se va apagando antes de llegar al visual
VGN=np.clip(np.hypot((x0-430)/900,(y0-1050)/1150),0,1.4)
from sdr import sdr
RL=np.memmap('vid/all.raw',np.uint16,'r').reshape(-1,1920,1080,3)
def noche(t):          # menos exposicion sobre el HDR, no sobre el SDR ya quemado: la cara conserva detalle y color
    g=dk(t);d=1-g;q=rs(RL[t],cv2.INTER_AREA).astype(f4)/65535;l=lin(sdr(q,.62*g**.9).astype(f4)[...,::-1]);Yl=(l@np.array([.0722,.7152,.2126],f4))[...,None];l=Yl+(l-Yl)*(1-.06*d);return (l*(1-.50*d*np.clip(VGN,0,1)**1.6)[...,None]).astype(f4)
def foc(t):          # el autofocus se va a medias al fondo y vuelve, con un pequeño rebote
    return float(np.interp(t,*zip(*FO)))
FO=((0,0),(54,0),(56,.10),(58,.42),(60,.78),(61.5,.88),(63,.80),(65,.42),(66.5,.10),(67.5,.0),(69,.13),(70.5,.10),(72,0),(200,0))
_q=np.array([proj(np.array([1.4,1.1,.3]),k)[0] for k in range(27,81)]);_h=_q-g1(_q,3.,axis=0);TEMB=lambda t:_h[int(np.clip(t-27,0,53))]
rq=np.random.default_rng(77);DEL=[]
for n_,ta,tb,z0,z1 in((15,40,78,.55,1.),(14,52.5,55,.42,.95),(9,65.5,68,.42,.95),(2,54,57,.26,.34),(1,66,69,.25,.33)):
    for _ in range(n_):
        z=rq.uniform(z0,z1);DEL.append(dict(t=rq.uniform(ta,tb),z=z,x=rq.uniform(760,1150),y=rq.uniform(420,1650),vx=-rq.uniform(17,34)/z**.7,vy=rq.uniform(-7,8)/z**.5,ay=rq.uniform(-.25,.45),s=rq.uniform(2.2,5.6)/z*(1.5 if z<.4 else 1),e=rq.choice([1,1,1.7,2.6]),a=rq.uniform(0,6.3),va=rq.uniform(-.22,.22),c=rq.choice(3,p=[.66,.20,.14]),g=rq.uniform(.55,1.)))
CD=np.array([[.04,.05,.85],[.34,.30,.62],[.40,.34,.16]])
def delante(o,t,k):
    for lo,hi,bl in((.6,2,1.5),(.4,.6,3.),(0,.4,8.)):
        L=np.zeros((H,W,3),f4);Aa=np.zeros((H,W),f4);n=0
        for p in DEL:
            if not lo<=p['z']<hi:continue
            d=t-p['t']
            if d<0 or d>34:continue
            fr=d/(1+.018*d);x=p['x']+p['vx']*fr+TEMB(t)[0]*.8/p['z']**.5;y_=p['y']+p['vy']*fr+.5*p['ay']*d*d+TEMB(t)[1]*.8/p['z']**.5
            if not -80<x<1160 or not -80<y_<2000:continue
            v=np.array([p['vx'],p['vy']+p['ay']*d])*.72;th=p['a']+p['va']*d;c,s_=np.cos(th),np.sin(th);h=p['s'];q=np.array([[-h*p['e'],-h],[h*p['e'],-h],[h*p['e'],h],[-h*p['e'],h]])*[1,.55+.45*abs(np.cos(th*1.7))]@np.array([[c,s_],[-s_,c]])+[x,y_]
            hull=cv2.convexHull(np.concatenate([q-v/2,q+v/2]).astype(f4))[:,0];ar=max(cv2.contourArea(q.astype(f4)),1)/max(cv2.contourArea(hull),1)          # la estela reparte la luz
            f=min(1,d/2.)*min(1,(34-d)/8.);al_=float(np.clip(ar*1.5,.25,1)*f*.8);pts=np.round(hull*SCL*16).astype(np.int32)
            cv2.fillConvexPoly(Aa,pts,al_,cv2.LINE_AA,4);cv2.fillConvexPoly(L,pts,[float(u) for u in CD[p['c']]*p['g']*(.55+.7*PLAT[t]+.5*GOLPE[t])*al_],cv2.LINE_AA,4);n+=1
        if n:
            b=bl*(1+.8*foc(t));L,Aa=G(L,b),G(Aa,b);o=o*(1-.45*Aa*k)[...,None]+(L+G(L,b*4+6)*.6)*k
    return o
rm_=np.random.default_rng(61);RONA=[(lambda q:(q/q.std()).astype(f4))(g0(np.pad(rm_.normal(0,1,(512,512)),64,'wrap'),q_)[64:-64,64:-64]) for q_ in(1.2,5,22)]
LDV=rm_.random(400);LGH=rm_.random(400)          # tramos de led fundidos y brillo de cada uno
AN,FO_=float(os.environ.get('AN','.048')),float(os.environ.get('FO_','.13'))          # ancho y fondo del marco, en metros
def marco(t,R,Cc,dirs,cu_,cv_,J,ins):
    # marco de chapa en la boca de la sala: cara de fuera, canto hacia dentro y tira de led medio fundida
    s1=(E0-Cc[2])/dirs[...,2];s2=(E0-FO_-Cc[2])/dirs[...,2];u1,v1=Cc[0]+s1*dirs[...,0]+cu_,Cc[1]+s1*dirs[...,1]+cv_;u2,v2=Cc[0]+s2*dirs[...,0]+cu_,Cc[1]+s2*dirs[...,1]+cv_
    rec=lambda u,v:np.stack([u-(uL(v)+AN),(uR(v)-AN)-u,v-(vT(u)+AN)],0)
    q1,q2=rec(u1,v1),rec(u2,v2);m1,m2=q1.min(0),q2.min(0)
    aa=lambda m:np.clip(m/(np.hypot(cv2.Sobel(m.astype(f4),cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(m.astype(f4),cv2.CV_32F,0,1,scale=1/8))+1e-6)/1.4+.5,0,1)
    i1,i2=aa(m1),aa(m2);cara=1-i1;canto_=i1*(1-i2)
    top1=q1.argmin(0)==2;top2=q2.argmin(0)==2;l1=np.where(top1,u1,v1);l2=np.where(top2,u2,v2)
    # profundidad del punto del canto: donde el rayo toca la chapa entre los dos planos
    f=np.clip(m1/np.maximum(m1-m2,1e-5),0,1)
    tex=lambda a,b,k,e:cv2.remap(RONA[k],np.float32((a*e)%511),np.float32((b*e)%511),cv2.INTER_LINEAR)
    g1_=tex(l1,m1+3,1,190)*.32+tex(l1,m1+3,2,110)*.38+tex(l1,m1*6+3,0,300)*.12;g2_=tex(l2,f*FO_+1,1,190)*.30+tex(l2,f*FO_+1,2,110)*.40
    ju1=np.abs(((l1/.32)%1)-.5)>.488;ju2=np.abs(((l2/.32)%1)-.5)>.488
    man=lambda a,b:np.clip(1.05-.85*np.clip(tex(a,b,2,260)*.9+tex(a,b,1,420)*.35-.15,0,1.1),.12,1)*np.where(tex(a,b,0,240)>1.9,.3,1)      # oxido y desconchones
    luz=np.maximum(big(J*ins[...,None],70),big(J*ins[...,None],200)*.9)
    c1=(.55*np.exp(g1_*.9))[...,None]*(luz*.13+np.array([.004,.0035,.005]));c1=c1*(np.where(ju1,.25,1.)*man(l1,m1+3))[...,None]
    bis=np.exp(-np.abs(m1+.004)/.0035)*(m1<.002);c1=c1+(bis*np.exp(g1_*.8))[...,None]*(luz*1.1*np.clip(.55+.5*tex(l1,l1*0+2,1,300),.05,1.4)[...,None]+np.array([.004,.003,.012]))          # arista que coge la luz de dentro
    c2=(np.exp(g2_*.8)*(.35+.9*f**1.3))[...,None]*(luz*.50+np.array([.004,.003,.012]));c2=c2*(np.where(ju2,.25,1.)*man(l2,f*FO_+1))[...,None]
    # tira de led por el canto, a pixeles, con tramos muertos
    n_=np.clip(np.floor(l2/.16).astype(int)+40,0,399);k_=np.where(LDV[n_]<.46,.02,.55+.6*LGH[n_]);k_=np.where((LDV[n_]>.46)&(LDV[n_]<.62),k_*(.25+.75*(np.sin(t*2.3+n_*5.)>0)),k_)
    px=np.clip((.42-np.abs(((l2/.0125)%1)-.5))/.10,0,1);tira=np.clip(1-np.abs(f-.70)/.055,0,1)**.7*px*k_
    c2=c2+tira[...,None]*np.array([.16,.13,1.35])*(.75+.9*BOM[t]+.5*GOLPE[t])*float(ON[t])
    nn_=lambda q:np.nan_to_num(q,nan=0.,posinf=0.,neginf=0.).astype(f4)      # rayos justo de canto
    return np.clip(nn_(nn_(c1)*nn_(cara)[...,None]+nn_(c2)*nn_(canto_)[...,None]),0,4),np.clip(nn_(cara)+nn_(canto_),0,1).astype(f4)
def frame(t):
    if t<27:
        o=enc(noche(t));gr=G(np.random.default_rng(t).normal(0,1,(H,W)),.8)*1.9;return o+gr[...,None]*.010,0.
    R,tt=pose(t);sf=1500*SCL*S;cxs,cys=540*SCL*S,960*SCL*S;w,hh=W*S,H*S;dn=lambda q:cv2.resize(np.asarray(q,f4),(W,H),interpolation=cv2.INTER_AREA)
    dx,dy=off[t-T0];x,y=x0-dx,y0-dy                                  # coordenadas pegadas a la cara
    hc=proj(KT(t),t)[0];hx,hy=x0-(hc[0]-hc0[0]),y0-(hc[1]-hc0[1])         # coordenadas pegadas al visual
    q0,q1=[proj(np.array([1.4,1.1,.3]),min(max(k,T0),112))[0] for k in(t-1,t+1)];mv=(q1-q0)/2;cm=proj(np.array([1.4,1.1,.3]),t)[0]
    src=cv2.imread(f'vid/src/{t:03d}.jpg');OR=rs(src,cv2.INTER_AREA).astype(f4)/255;oc=lin(OR)
    # ---- recorte
    al=rs(cv2.imread(f'vid/m4/{t:03d}.png',0),cv2.INTER_AREA).astype(f4)/255;pm=rs(cv2.imread(f'vid/m2/p{t:03d}.png',-1),cv2.INTER_AREA).astype(f4)/255;pm[...,2]*=np.clip((y-1170)/60,0,1);pm=pm**1.6
    ker=lambda q:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,int(q*SCL)|1),)*2);hd=np.clip(G(cv2.dilate(((pm[...,1]>.2)&(al>.4)).astype(f4),ker(55)),10),0,1)*np.clip((1180-y)/60,0,1);a=al[...,None]
    # ---- marco de la entrada: rayo por pixel
    Rt=R.T;Cc=-Rt@tt;dirs=np.stack([(x0-540)/1500,(y0-960)/1500,np.ones_like(x0)],-1)@Rt.T.astype(f4);s=(E0-Cc[2])/dirs[...,2];uu=Cc[0]+s*dirs[...,0];vv=Cc[1]+s*dirs[...,1]
    gu=np.hypot(cv2.Sobel(uu.astype(f4),cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(uu.astype(f4),cv2.CV_32F,0,1,scale=1/8))+1e-6;gv=np.hypot(cv2.Sobel(vv.astype(f4),cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(vv.astype(f4),cv2.CV_32F,0,1,scale=1/8))+1e-6
    # boca de la tienda: pilar, cartel y pared negra, los tres en 3D; al salir manda el borde medido en la imagen
    pb_=np.array([uL(.2),.2,E0]) if t<60 else np.array([uR(.2),.2,E0]);mb=[proj(pb_,min(max(k_,T0),112))[0] for k_ in(t-1,t+1)];bl=1.6+.33*min(float(np.hypot(*(mb[1]-mb[0])))/2,50.);cl_=lambda q:np.clip(np.nan_to_num(q,nan=-1e4,posinf=1e4,neginf=-1e4),-1e4,1e4);dL=cl_((uu-uL(vv))/gu);d1=cl_((uR(vv)-uu)/gu);d2=cl_((vv-vT(uu))/gv)
    if t>=84:
        ww=float(np.clip((t-83)/3.,0,1));(ja,jb),(sa,sb),lx=HU[min(t,112)];d1=d1*(1-ww)+ww*(ja+jb*y0-x0+7+min(.5*float(np.hypot(*mv)),12));d2=d2*(1-ww)+ww*(y0-sa-sb*x0)/np.hypot(1,sb)
        if t>=98:dL=np.minimum(dL,x0-lx)
        if t>112:d1=d1*0-99
    ins=(np.clip(dL/bl+.5,0,1)*np.clip(d1/bl+.5,0,1)*np.clip(d2/bl+.5,0,1)*(s>0)).astype(f4)
    vis=float((ins*(1-al)).sum()/max((1-al).sum(),1));k=float(sm_(t,25,46))*(1-SAL(t))
    if False:
        o=enc(oc);gr=G(np.random.default_rng(t).normal(0,1,(H,W)),.8)*1.9;return o+gr[...,None]*.010,k
    # ---- sala
    V3=verts(t);uw,vw,ew=V3.T;occ=np.zeros((R_,C_),f4);q=(ew<.45)&(ew>-.1);ii,jj=(vw[q]/pitch).astype(int),((uw[q]-U0)/pitch).astype(int);g=(ii>=0)&(ii<R_)&(jj>=0)&(jj<C_);occ[ii[g],jj[g]]=1;near_=np.clip(g0(cv2.dilate(occ,np.ones((41,41))),12)*1.3,0,1);occ=np.clip(g0(cv2.dilate(occ,np.ones((5,5))),9)*1.2,0,1)
    cut=np.zeros((R_,C_),f4);q=np.abs(ew)<.02;ii,jj=(vw[q]/pitch).astype(int),((uw[q]-U0)/pitch).astype(int);g=(ii>=0)&(ii<R_)&(jj>=0)&(jj<C_);cut[ii[g],jj[g]]=1;cut=cv2.dilate(cut,np.ones((3,3)))
    out=np.zeros((hh,w,3),f4);zb=np.zeros((hh,w),f4);em=zb.copy()
    for m,(o0,du,dv,nn,tx,h_,ph,sc) in enumerate(ROOM):
        if m==7 and Cc[0]>3.25:continue      # la camara ya ha cruzado esa pared
        tx=vivo(tx,ph,sc,t,m)*(.80+.62*BOM[t]+.38*CAJA[t]*(ph[...,None]>.45)+.55*GOLPE[t])
        if m==0:h_=h_*(1-near_)*.6;tx=tx*(1-.75*occ-.25*near_)[...,None]+(g0(cut,3)*.8+g0(cut,10)*.6)[...,None]*np.array([.10,.09,1.])
        if m in(2,6):h_=h_*0
        if m in(1,5):tx=tx+(float(sm_(t,80,88))*(.30+.4*BOM[t])*(.75+.25*np.sin(np.arange(tx.shape[0])*.9))[:,None,None]*np.array([.03,.026,.36])).astype(f4)
        nv,nu=tx.shape[:2];ix=np.repeat(np.arange(nu+1),2)[1:-1];iy=np.repeat(np.arange(nv+1),2)[1:-1];cx_=np.repeat(np.arange(nu),2);cy_=np.repeat(np.arange(nv),2);gx,gy=np.meshgrid(ix.astype(f4),iy.astype(f4));e_=h_[cy_][:,cx_]
        P=(o0+gx[...,None]*pitch*du+gy[...,None]*pitch*dv+e_[...,None]*nn)@R.T+tt;P=np.ascontiguousarray(P.astype(f4));gg=np.ascontiguousarray(np.dstack([gx,gy,gx*0,.55+2.2*e_]).astype(f4));tx=np.ascontiguousarray(np.clip(tx,0,3).astype(f4))
        LR.ras(fp(P),fp(gg),len(ix),len(iy),fp(tx),nu,nv,F(pitch),F(sf),F(cxs),F(cys),w,hh,fp(out),fp(zb),fp(em))
    # ---- personaje
    Pc=np.ascontiguousarray((V3.astype(float)@R.T+tt).astype(f4));zc_=np.zeros((hh,w),f4);pos=np.zeros((hh,w,3),f4);LT.tri(fp(Pc),TR.ctypes.data_as(ct.POINTER(ct.c_int)),len(TR),F(sf),F(cxs),F(cys),w,hh,fp(zc_),fp(pos))
    rel=(pos-tt.astype(f4))@R.astype(f4);cu,cv_,ce=rel[...,0],rel[...,1],rel[...,2];on=(zc_>0)&(ce>0)
    bt=cv2.imread(f'vid/b7/r{t:03d}.png',-1) if t<113 else np.zeros((960,540,4),np.uint16);bt=bt.astype(f4)/65535;bt=cv2.resize(bt,(w,hh),interpolation=cv2.INTER_LINEAR);ba=bt[...,3:];rgb=bt[...,:3]
    fz=1-np.clip(cv2.GaussianBlur(ba[...,0],(0,0),7*SCL*S)*2-1,0,1);rgb=rgb*1.12+(fz*ba[...,0])[...,None]*np.array([.03,.025,.65],f4)+np.clip(rgb-.12,0,None)*1.3;lm=rgb.max(2,keepdims=True);rgb=rgb*np.where(lm>.45,(.40+.36*np.tanh((lm-.45)/.5))/np.maximum(lm,1e-4),1)
    fu,fv=cu/pitch,cv_/pitch;d=np.hypot(fu-np.floor(fu)-.5,fv-np.floor(fv)-.5);dot=np.where(on,np.clip((.42-d)/.10,0,1)*1.35+.42,1.);dot=1+(dot-1)*.5;rgb=rgb*dot[...,None]+np.array([.006,.005,.010],f4)
    rgb=rgb+(np.exp(-np.clip(ce,0,None)/.035)*on)[...,None]*np.array([.06,.05,.75],f4);jag=(np.sin(np.floor(cv_/pitch/3)*12.9898)*43758.5453)%1;ba=ba*(1-(on&(ce<.10*jag))[...,None])*(on|(zc_==0))[...,None]
    ca,cc=dn(ba[...,0])[...,None],dn(rgb*ba);o=dn(out)
    # estela: poses anteriores
    tr=np.zeros((H,W,3),f4)
    for m,(b_,wt,sg_) in enumerate(((5,.62,1.5),(9,.40,2.6),(14,.24,4.))):
        fn=f'vid/b7/r{t-b_:03d}.png'
        if not os.path.exists(fn):continue
        e=rs(cv2.imread(fn,-1).astype(f4)/65535);sh_=proj(KT(t),t)[0]-proj(KT(t-b_),max(t-b_,T0))[0];c,ae=e[...,:3],e[...,3:];lu=c@np.array([.2,.4,.4],f4);c=c*.22+lu[...,None]*np.array([.10,.09,1.25],f4);fe=(np.clip((1080-x0)/170,0,1)*np.clip(y0/120,0,1))[...,None];fe=fe*fe*(3-2*fe);ae=ae*fe;ed=np.clip(ae[...,0]-G(ae[...,0],14),0,1)[...,None]*np.array([.10,.08,.9],f4)
        rr=np.random.default_rng(100+m+t//2).random(140).repeat(14);ry=np.clip(y0.astype(int),0,1919);rn=rr[ry];q=(c*1.5+ed*1.2)*(.65+.85*CAJA[t]+.5*GOLPE[t])*ae*((np.sin(y0*2*np.pi/7.)>-.25)*(rn>.12+.14*m))[...,None]
        q=cv2.remap(q.astype(f4),np.float32(Xp-sh_[0]*SCL+(rn>.86-.22*CAJA[t])*(18+46*CAJA[t])*SCL),np.float32(Yp-sh_[1]*SCL),cv2.INTER_LINEAR);tr=np.maximum(tr,G(q,sg_*.6)*wt)
    o=o+tr*(1-ca)*1.5;o=o*(1-ca)+cc
    # trozos y polvo en 3D
    zz_=np.maximum(zb,np.where(on,zc_,0)).astype(f4);ag=t-pb;live=(ag>=0)&(ag<pl_);c0=np.zeros((NP,3))
    for q in np.where(live)[0]:
        vb=verts(int(pb[q]));c0[q]=vb[int(pv[q]*len(vb))]
    c0=c0+pd_*ag[:,None]*(1-ag/pl_*.35)[:,None]+np.array([0,.00035,0])*(ag**2)[:,None];live&=c0[:,2]>.0;c1=c0[live]@R.T+tt;fd=np.clip((pl_-ag)/6,0,1)[live][:,None];an=(psp*ag)[live][:,None];r1=pr1[live]*np.cos(an)+pr2[live]*np.sin(an);r2=np.cross(r1,np.cross(pr1[live],pr2[live]));sx=(psz[live][:,None])*pel[live]*fd;sy=psz[live][:,None]*fd
    q4=np.stack([c1-sx*r1-sy*r2,c1+sx*r1-sy*r2,c1+sx*r1+sy*r2,c1-sx*r1+sy*r2],1).astype(f4);col=np.where(pv[live][:,None]>.62,np.array([[.55,.50,.62]]),np.array([[.06,.10,.62]]))*pg[live]*(.55+.75*PLAT[t])+np.array([.02,.018,.20])
    def lay(q4,col,zd,sets,add=False):
        nonlocal o
        for lo,hi,bl,gn in sets:
            m=(zd>=lo)&(zd<hi)
            if not m.any():continue
            o2=np.zeros((hh,w,3),f4);a2=np.zeros((hh,w),f4);qa=np.ascontiguousarray(q4[m]);ca_=np.ascontiguousarray((col[m]*gn).astype(f4));LR.quads(fp(qa),fp(ca_),int(m.sum()),F(sf),F(cxs),F(cys),w,hh,fp(o2),fp(a2),fp(zz_))
            o=o+G(dn(o2),bl) if add else o*(1-G(dn(a2),bl)[...,None])+G(dn(o2),bl)
    lay(q4,col,c1[:,2],((1.7,99,.9,1),(1.2,1.7,2.,1),(.2,1.2,5.,1)))
    D0=DP+.02*np.sin(Dph+t*.05)+np.array([0,-.0006,.0004])*(t-75);dc=np.linalg.norm(D0-KT(t),axis=1);D1=D0@R.T+tt;ok=(D1[:,2]>.35)&(D0[:,2]>.02)&(D0[:,2]<E0);D1,dl,rr_=D1[ok],Dl[ok],DR[ok];wk=np.exp(-dc[ok]/.45)[:,None];dcol=(wk*np.array([.72,.88,.80])*1.5+(1-wk)*np.array([.10,.09,.62])*1.1+.10)*dl
    rm=np.maximum(rr_,.8/sf*D1[:,2])[:,None]*.85;X_,Y_=np.array([1.,0,0]),np.array([0,1.,0]);q4=np.stack([D1-rm*X_-rm*Y_,D1+rm*X_-rm*Y_,D1+rm*X_+rm*Y_,D1-rm*X_+rm*Y_],1).astype(f4);lay(q4,dcol,D1[:,2],((1.55,99,.75,1.1),(1.0,1.55,1.7,2.2),(.35,1.0,4.5,5.)),True)
    o=o*ON[t];I=o;zz=dn(np.where(zb>0,1/np.maximum(zb,1e-3),6));Z=np.where(ca[...,0]>.5,dn(np.where(on,1/np.maximum(zc_,1e-3),0))/np.maximum(dn(on),1e-3),zz);fog=(1-np.exp(-np.clip(zz-1.6,0,None)*.16))[...,None];I=I*(1-.35*fog*(1-ca))+fog*np.array([.012,.008,.085],f4)*(1-ca)+np.array([.006,.005,.010],f4)
    # ---- cine: interior
    hero=G(np.clip(ca[...,0]*5,0,1),2);fall=np.exp(-np.hypot((hx-830)/620,(hy-760)/760)**2*.9);fall=np.maximum(fall,.52*float(sm_(t,79,86)));room=I*(.20+.55*fall)[...,None];lI=I.max(2,keepdims=True);Q=I*.60/(1+lI*.45)*1.05;Q=Q+(Q-G(Q,6))*.35;J=np.clip((room*(1-hero[...,None])+Q*hero[...,None])*1.12-.006,0,None).astype(f4)
    coc=G(np.clip(np.abs(1/np.maximum(Z,.3)-1/1.7)*26-1,0,11)*(1-hero*.92),5)*(1-.92*foc(t));lv=[0,2.2,5,10];st=[J]+[G(J,q) for q in lv[1:]];D=np.zeros_like(J)
    for m in range(3):
        tq=np.clip((coc-lv[m])/(lv[m+1]-lv[m]),0,1)[...,None];s_=(coc>=lv[m])&((coc<lv[m+1])|(m==2));D[s_]=(st[m]*(1-tq)+st[m+1]*tq)[s_]
    J=D;MK,mk_=marco(t,R,Cc,dirs,0.,0.,J,ins);sal=np.clip(ca[...,0]*(dn(np.where(on,ce,0))/np.maximum(dn(on),1e-3)>E0-FO_*.5),0,1);mk_=mk_*(1-sal);J=J*(1-mk_)[...,None]+MK*(1-sal)[...,None]
    ln=min(float(np.hypot(*mv))*.5,42 if t<48 else 90)*SCL
    if ln>1.2:                                                       # desenfoque de movimiento de la camara real
        n_=int(ln)|1;kk=np.zeros((n_+2,n_+2),f4);c_=(n_+2)//2;v_n=mv/np.hypot(*mv)*ln/2;cv2.line(kk,(int(round(c_-v_n[0])),int(round(c_-v_n[1]))),(int(round(c_+v_n[0])),int(round(c_+v_n[1]))),1,1);kk/=kk.sum();J=cv2.filter2D(J,-1,kk);ins=cv2.filter2D(ins,-1,kk) if t>45 else ins
    q=cv2.resize(np.clip(J-.10,0,None),(W//4,H//4),interpolation=cv2.INTER_AREA);c0_=((960+hc[0]-hc0[0])*SCL/4,(820+hc[1]-hc0[1])*SCL/4);acc=np.zeros_like(q);wt=0
    for i in range(0,36,2):
        z_=1+i*.045;w_=.93**i;acc+=w_*cv2.warpAffine(q,np.float32([[z_,0,c0_[0]*(1-z_)],[0,z_,c0_[1]*(1-z_)]]),(W//4,H//4));wt+=w_
    ray=rs(cv2.GaussianBlur(acc/wt,(0,0),1.8),cv2.INTER_CUBIC);sm=np.clip(1+.55*smoke(cm[0],cm[1],t),.2,2.2)[...,None];fogc=big(J,190);J=J+ray*sm*(.24+.20*BOM[t]+.16*GOLPE[t])+fogc*sm*(.08+.09*BOM[t])
    # ---- exterior: sin el velo del tubo, y recibiendo la luz del visual
    ext=oc.copy();em_=(ins<.5)&(al<.05);vl=np.percentile(ext[em_],12,axis=0) if em_.sum()>500 else np.zeros(3);sp=big(J*ins[...,None],150);ex=np.clip(ext-vl*.85,0,None)*.46+ext*sp*1.6+sp*.05;bs=7*float(sm_(t,60,72));ex=G(ex,bs) if bs>.4 else ex
    J=J*ins[...,None]+ex.astype(f4)*(1-ins[...,None])
    nr=noche(t);pq_=al>.9;ve=np.percentile(nr[pq_][::7],2,axis=0)*.85*float(sm_(t,30,36))*(1-.8*SAL(t));nr=np.clip(nr-ve*(.35+.65*a),0,None)
    qh=rs(RL[t],cv2.INTER_AREA).astype(f4)/65535;hh_=sdr(qh,.17).astype(f4)[...,::-1];lo_=np.percentile(hh_[::4,::4],1.5,axis=(0,1));lp_=np.percentile(hh_[pq_][::7],1.5,axis=0);lo_=lo_+np.maximum(lp_-lo_,0)*VP;hh_=lin(np.clip((hh_-lo_*.85)/(1-lo_*.85),0,1));Yh=(hh_@np.array([.0722,.7152,.2126],f4))[...,None];hh_=Yh+(hh_-Yh)*.86
    fc_=(pm[...,0]>.5)&(al>.95);lh=float(np.median(big(Yh[...,0],14)[fc_][::5]));hh_=hh_*(.044/max(lh,1e-4));kc=float(sm_(t,27,40))*(1-SAL(t));nr=nr*(1-kc*a)+hh_*kc*a if True else nr;KC_=kc
    # ---- el
    E_=np.asarray(RL[t],f4)/65535;E_=rs(E_,cv2.INTER_AREA);SC=np.where(E_<=.5,E_*E_/3,(np.exp((E_-.55991073)/.17883277)+.28466892)/12);Yq=SC@np.array([.2627,.678,.0593],f4);V0=float(np.percentile(Yq[al>.9][::7],1.5));Y=np.maximum(SC@np.array([.2627,.678,.0593],f4)-V0*.80,2e-4).astype(f4)
    er=cv2.erode(al,ker(5));nb=lambda v,s,kq=4:big(v*er,s,1 if s<8 else 2 if s<16 else kq)/np.maximum(big(er,s,1 if s<8 else 2 if s<16 else kq),.02)
    Yi=np.where((er>.6)|((hd>.5)&(al>.12)),Y,nb(Y,6));lg=lambda v:np.log(np.maximum(v,1e-4));l0=lg(Yi);n16,n60=lg(nb(Yi,16)),lg(nb(Yi,60));d1=l0-n16;d2_=lg(nb(Yi,3))-n60;hg=l0-lg(nb(Yi,7))
    pq=pm[...,:4]**2;ps=pq/np.maximum(pq.sum(2,keepdims=True),.06);bod=np.clip((y-1470)/60,0,1);face=G(ps[...,0],3)*al*(1-bod);hair=G(ps[...,1],3)*al*(1-bod)*np.clip((1400-y)/80,0,1);jac=bod*al;clr=sm_(G(pm[...,3],3),.38,.62);face=np.clip(1-clr,0,1)*al*(1-bod)-hair;face=np.clip(face,0,1)*np.clip((1420-y)/60,0,1);col_=np.clip(1-face-hair-jac,0,1)*al
    det=np.exp(np.clip(d2_*(.95*face+1.0*hair+1.15*jac+1.0*col_)+d1*(.55*face+.7*hair+.7*jac+.35*col_),-2.2,1.25));own=np.clip(oc/np.maximum(oc@np.array([.0722,.7152,.2126],f4),2e-3)[...,None],0,3.6)
    alb=(face[...,None]*np.array([.60,.86,1.58])+hair[...,None]*np.array([.84,.96,1.16])+jac[...,None]*np.array([.22,.32,3.1])+col_[...,None]*(np.array([.72,.95,1.25])*.6+own*.4))*(face*.40+hair*.062+jac*.17+col_*.36)[...,None]
    dz=np.load(f'vid/dep/{t:03d}.npz');lo_,hi_p=PR['P'][t-T0];db=(rs(dz['d'].astype(f4),cv2.INTER_CUBIC)-lo_)/(hi_p-lo_);tp=int(dz['top']);d2=np.zeros((1920,1080),f4);d2[tp:tp+1080]=cv2.resize(dz['d2'].astype(f4),(1080,1080),interpolation=cv2.INTER_CUBIC);d2=rs(d2);vm=(al>.95)&(y0>tp+30)&(y0<tp+1050)
    kq=np.linalg.lstsq(np.c_[d2[vm][::37],np.ones(len(d2[vm][::37]))],db[vm][::37],rcond=None)[0];d2=d2*kq[0]+kq[1];wf=G((face+col_)*vm,22)*np.clip((tp+1000-y0)/90,0,1);dd=np.clip(db*(1-wf)+d2*wf,-.6,1.5);dd=np.where(er>.6,dd,nb(dd,8));dd=nb(dd,3.5)
    sob=lambda q,a_,b_:cv2.Sobel(np.asarray(q,f4),cv2.CV_32F,a_,b_,ksize=5,scale=1/128)*SCL;so3=lambda q,a_,b_:cv2.Sobel(np.asarray(q,f4),cv2.CV_32F,a_,b_,ksize=3,scale=1/8)*SCL
    gx,gy=sob(dd,1,0),sob(dd,0,1);pp=int(200*SCL);pad=cv2.copyMakeBorder((G(al,3.5)>.5).astype(np.uint8),0,pp,pp,0,cv2.BORDER_REPLICATE);dt=cv2.distanceTransform(pad,cv2.DIST_L2,5)[:H,pp:]/SCL
    def dome(r_,s_):
        q=G(np.sqrt(np.clip(1-(1-np.clip(dt/r_,0,1))**2,0,1))*r_,s_);return so3(q,1,0),so3(q,0,1)
    ax,ay=dome(105.,17);bx,by=dome(46.,3);hw=hair;nx=-gx*330*(1-.6*hw)-ax*(.25+hw)-bx*.55;ny=-gy*330*(1-.6*hw)-ay*(.15+hw)-by*.45;N=np.dstack([nx,ny,np.ones_like(nx)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    sd=G(np.minimum(dt,95.),15);ox,oy=-so3(sd,1,0),-so3(sd,0,1);on_=np.maximum(np.hypot(ox,oy),.15);ox/=on_;oy/=on_
    def L(v,p=1.):
        v=np.array(v,f4);v/=np.linalg.norm(v);return np.clip(N@v,0,1)**p
    near=np.exp(-((y-900)/820)**2);Lc=np.array([.17,.20,1.]);Lh=np.array([.50,.50,1.]);Wr=np.array([.93,.94,1.]);Tc_=np.array([.31,.28,1.]);Rc=np.array([.10,.10,1.])
    key=L((.90,-.22,-.22),1.55)*near;mid=L((.80,-.28,.30),2.6)*near*np.clip((x-200)/330,0,1);gz=np.clip(1-N[...,2],0,1)**2*np.clip(N[...,0]*.85-N[...,1]*.45,0,1)*near;side=np.clip(ox*.80-oy*.60,0,1);ancho=np.exp(-dt/26.)*side*near;sh=np.exp(np.clip(d2_,-1.6,.6));K=(key*2.35+mid*.24)*det**1.12
    macro=np.exp(np.clip(lg(nb(Yi,9))-lg(nb(Yi,75)),-1.3,.9)*(face+.55*jac+.4*col_));fr_=1-.52*np.exp(-(((x-512)/60)**2+((y-1000)/66)**2)**1.6);Kf=fr_*(key*1.5+mid*.22)*det**1.45*macro
    gr_=L((.90,-.16,-.66),1.35)*near;Kc=fr_*(gr_*1.05+L((.93,-.16,-.22),1.5)*near*np.exp(-dt/58.)*.34+mid*.075)*det**1.35*macro;Kf=Kf*(1-face)*(1-.30*col_)+Kc*face
    r0=np.clip(Kf/1.7,0,1)[...,None];t1=np.clip(r0/.42,0,1);t2=np.clip((r0-.42)/.58,0,1);t2=t2*t2*(3-2*t2);ramp=(np.array([.10,.045,1.])*(1-t1)+np.array([.12,.25,1.])*t1)*(1-t2)+np.array([.46,.60,1.])*t2
    ill=Kf[...,None]*ramp+((gz*1.5*sh+ancho*.35*RIM)*(1-.55*face))[...,None]*Lh*det[...,None]+(L((.10,-.92,-.42),1.5)*.22*det)[...,None]*Tc_+(L((-.62,-.55,.55),1.5)*np.exp(-((y-700)/900)**2)*.028*det)[...,None]*Rc+(det*.0075)[...,None]*(Tc_*.8+.2);M=alb*ill
    st_h=np.exp(np.clip(hg*3+d1*1.2,-2.6,1.45));rg=np.clip((x-150)/260,0,1);arc=np.exp(-dt/40.)*side*.62*(.25+.75*rg)+np.exp(-dt/13.)*side**.7*(.45+.75*rg);M+=(hair*arc*near*st_h*.110*(.25+.75*RIM))[...,None]*(Lh*.65+Lc*.35)
    wh=sm_(ox*.93-oy*.37,.12,.62);lej=sm_(y,1520,1800)[...,None];Wf=Wr*(1-lej)+np.array([.20,.19,1.])*lej;tx=np.clip(st_h*hair+(.6+.4*sh)*(1-hair),.35,1.8);dd_=np.maximum(dt-1,0);M+=RIM*(np.where(dt>0,1,.45)*(np.exp(-dd_/2.4)*1.45+np.exp(-dd_/7.)*.22)*wh*(.72+.28*np.clip(tx,0,1.4)))[...,None]*Wf*(1-.45*lej)
    up=np.clip(-oy*.9+.15,0,1);M+=RIM*((np.exp(-dd_/9.)*.20+np.exp(-dd_/26.)*.085)*tx*(1-wh)*(.35+.65*up)*(1-.35*sm_(y,1560,1880)))[...,None]*np.array([.10,.085,1.])
    hv=np.array([.62,-.24,.75],f4);hv/=np.linalg.norm(hv);nh=np.clip(N@hv,0,1);por=np.exp(np.clip(hg*2.2+d1*1.6,-2,1.3));pk=np.clip((d1*1.25+d2_*.55)-.05,0,.6)/.6;spec=(G(nh**38,7)*.24*por*np.clip(Kf*1.6,0,1)+pk**1.4*.50*np.clip(Kf*1.3,0,1)*fr_)*face*np.clip((x-330)/110,0,1)*near*.55+(pk**1.5*.16*np.clip(K,0,1))*(jac+col_);M+=spec[...,None]*Wr
    mm_=M.max(2,keepdims=True);M=M*np.where(mm_>.30,(.36+.50*np.tanh((mm_-.36)/.62))/np.maximum(mm_,1e-4),1)
    F0=M;vt=float(sm_(t,34,37)*(1-sm_(t,47,52))+sm_(t,77,81)*(1-sm_(t,86,91)))
    if vt>0:      # velo azul del tubo: se mide en el pelo, que deberia ser casi negro, y se resta suave
        hm=(hair*er).astype(f4);hb_=(hm>.6)&(al>.95);vl_=big((nr*hm[...,None]).astype(f4),90)/np.maximum(big(hm,90),.004)[...,None];rt=np.clip(np.percentile(nr[hb_][::7],15,axis=0)/np.maximum(nr[hb_][::7].mean(0),1e-5),0,.9) if hb_.sum()>500 else np.zeros(3)
        nr=np.clip(nr-vl_*rt*.85*(.35+.65*hair)[...,None]*vt*a,nr*.12,None).astype(f4);Yh=(nr@np.array([.0722,.7152,.2126],f4))[...,None];nr=nr*(1-.8*vt*hair[...,None])+Yh*np.array([.80,.97,1.24],f4)*.8*vt*hair[...,None]
    hq=(hair>.6)&(al>.95)
    if hq.sum()>500:
        hl=float((nr[hq]@np.array([.0722,.7152,.2126],f4)).mean());gh=float(np.clip(.0125/max(hl,1e-5),.5,1.25));nr=nr*(1+(gh-1)*kc*G(hair,3)[...,None])
    yl=np.maximum(nr@np.array([.0722,.7152,.2126],f4),1e-5);lo_y=nb(yl.astype(f4),14);md_=float(np.median(lo_y[(face>.6)&(al>.9)][::5]));MD.setdefault('m',[]).append(md_)
    tono=np.clip(lo_y/max(md_,1e-4),.05,3)**.42;lado=.42+.58*sm_(N@(np.array([.86,-.22,.46],f4)/1.0),.05,.85);baja=1-.45*sm_(y,1250,1900);gn=min(1.15,(.046/max(md_,1e-4))**.75);print('  md',t,round(md_,4),round(gn,2));sb=tono*lado*baja*SOM*gn
    M=nr*(1+(sb-1)*k)[...,None]
    if RIM>0:M=M+RIM*k*((np.exp(-np.maximum(dt-1,0)/2.4)*1.1+np.exp(-np.maximum(dt-1,0)/8.)*.2)*np.where(dt>0,1,.45)*sm_(ox*.93-oy*.37,.12,.62)*near)[...,None]*np.array([.42,.40,1.])
    FL=float(np.interp(t,[34,40,41,44,46,86,89,101,105],[9,14,26,26,9,9,26,26,9]));e2=cv2.erode((al>.97).astype(f4),ker(17+int(FL>12)*26));f1,w1=big(M*e2[...,None],8,1),big(e2,8,1);f2_,w2=big(M*e2[...,None],26,2),big(e2,26,2);dentro=np.where(w1[...,None]>.04,f1/np.maximum(w1,1e-3)[...,None],f2_/np.maximum(w2,1e-3)[...,None])
    di=cv2.distanceTransform((al>.9).astype(np.uint8),cv2.DIST_L2,5)/SCL;wb_=np.where(al>.9,np.exp(-np.maximum(di-2,0)/FL),1.)[...,None]*np.clip(w2*25,0,1)[...,None];lM=M.max(2,keepdims=True);lD=dentro.max(2,keepdims=True);M=M*(1-wb_)+dentro*np.clip(lM/np.maximum(lD,1e-4),.55,1.06 if FL<12 else .92)*wb_
    fo=foc(t)
    if fo>0:
        ab=G(al,8.5*fo);M=G(M*a,8.5*fo)/np.maximum(ab,.02)[...,None];al=ab;a=al[...,None]
    # ---- montaje
    wrap=big(J*(1-a),16,2)*1.3*np.clip(1-big(al,9,2),0,1)[...,None]*a;do_=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5)/SCL;Jb=big(np.minimum(J,.6),75,4);J=J+np.clip(Jb*1.25+np.array([.010,.008,.075])*ins[...,None]-J,0,None)*np.exp(-do_/95.)[...,None]*.92*HALO*(1-hero[...,None])*ins[...,None]
    o=J*(1-a)+(M+wrap*.22*k+ray*sm*.035+fogc*sm*.012)*a;hi=np.clip(o-.30,0,None).astype(f4);o=o+G(hi,3)*.08+G(hi,11)*.07+big(hi,45)*.08+big(hi,130)*.05+big(hi@np.array([.3,.4,.3],f4),16,2)[...,None]*np.array([.02,.03,.16])*.7
    o=o*(1-.42*np.clip(np.hypot((x0-600)/900,(y0-900)/1250),0,1.3)**2.4)[...,None]*1.35;lm=o.max(2,keepdims=True);o=o+np.clip(lm-.8,0,None)*.12;o=o*(1+o/9.)/(1+o)*1.25;e=enc(o);e=e+.10*(e-.32)*np.clip(e*(1-e)*4,0,1);e=e*.975+np.array([.022,.016,.012])*np.clip(1-e.max(2,keepdims=True)/.35,0,1)*.35+.002
    # ---- capa comun de efectos
    i=lin(e);i=.82*i+.18*G(i,1.)
    pas=lambda v,p,q:v*np.clip((v.max(2,keepdims=True)-p)/q,0,1)**1.5
    B0_=(pas(i,.16,.45)*(1-a)+pas(i,.30,.5)*a*.75).astype(f4);blo=(G(B0_,3)*.20+G(B0_,9)*.22+G(B0_,24)*.24+big(B0_,60,4)*.30+big(B0_,150)*.34)*np.array([.92,.92,1.06]);o=1-(1-np.clip(i,0,1)*.98)*(1-np.clip(blo*1.15,0,.92))
    q=cv2.resize(np.clip(i*(1-a)-.42,0,None).astype(f4),(W//4,H//4),interpolation=cv2.INTER_AREA);sk=rs(cv2.GaussianBlur(q,(0,0),sigmaX=62*SCL,sigmaY=.55))+.5*rs(cv2.GaussianBlur(q,(0,0),sigmaX=16*SCL,sigmaY=.5));o=o+(sk@np.array([.3,.4,.3],f4))[...,None]*np.array([.75,.55,1.])*1.5
    s2=np.clip(1+.6*smoke(cm[0]*1.4+300,cm[1]*1.4+90,t*1.6),.1,2.4);den=np.clip((x-120)/900,0,1)*np.exp(-((y-900)/900)**2);air=big(i,240);air=air/max(float(air.max()),1e-3);o=o+(s2*(.007+.040*den))[...,None]*(np.array([.16,.13,1.])*.75+air*.25)
    b_=1+.1125*np.sin(y0/1920*2*np.pi*5.2+.6+x0/1080*.25-(t-75)*.42)+.045*np.sin(y0/1920*2*np.pi*10.4+1.9-(t-75)*.75);o=o*b_[...,None]
    c75=proj(np.array([1.4,1.1,.3]),75)[0];Df=np.zeros((H,W,3),f4)
    for px,py,pr_,pb_,s_,par in FDp:
        Lq=np.zeros((H,W,3),f4);X1=(px+(cm[0]-c75[0])*par*.7+(t-75)*.5)%1300-110;Y1=(py+(cm[1]-c75[1])*par*.7-(t-75)*.35-150)%1850+90;lt=np.exp(-((X1-860)/620)**2-((Y1-860)/760)**2)
        for A1,B1,C1,D1_ in zip(X1,Y1,pr_,pb_*lt):cv2.circle(Lq,(int(A1*SCL*8),int(B1*SCL*8)),max(1,int(C1*SCL*8)),(float(.80*D1_),float(.82*D1_),float(D1_)),-1,cv2.LINE_AA,3)
        Df+=G(Lq,s_)
    o=o+Df*.9*(1-a);Yo=o@np.array([.0722,.7152,.2126]);o=o+np.exp(-Yo/.045)[...,None]*np.array([.0030,.0012,.0030]);e=np.power(np.clip(o/(1+o*.18)*1.22,0,1),1/2.2);e=np.clip(e+.06*(e-.36)*np.clip(e*(1-e)*4,0,1),0,1).astype(f4)
    rr=np.hypot((x0-540)/540,(y0-960)/960);cz=np.dstack([cv2.warpAffine(e[...,q_],np.float32([[s_,0,W/2*(1-s_)],[0,s_,H/2*(1-s_)]]),(W,H),borderMode=cv2.BORDER_REPLICATE) for q_,s_ in((0,1.0018),(1,1.),(2,.9982))]);wq=np.clip((rr-.45)/.6,0,1)*(1-np.clip(G(cv2.dilate(al,ker(61)),14),0,1));e=e*(1-wq[...,None])+cz*wq[...,None];e=e*(1-.20*np.clip(rr-.55,0,1))[...,None]
    # ---- mezcla con lo real segun k; el interior siempre es visual
    w_=np.maximum(k,(ins*(1-al)))[...,None];e=enc(nr*(1-w_)+lin(e)*w_);rn=np.random.default_rng(5000+t);gr=G(rn.normal(0,1,(H,W)),.8)*1.9*min(1,SCL*1.2);gc=np.dstack([G(rn.normal(0,1,(H,W)),1.)*1.9 for _ in range(3)]);m_=e.mean(2);e=e+(gr[...,None]*.020+gc*.009)*((.35+1.1*np.sqrt(np.clip(m_*(1-m_),0,1)))*(.45+.55*k))[...,None]
    return e,k
if __name__=='__main__':
    for t in [int(q) for q in sys.argv[1].split(',') if q] if ',' in sys.argv[1] or len(sys.argv)<3 else range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
        
        if os.path.exists(f'{OUT}/{t:03d}.png') or os.path.exists('PARA2'):continue
        s_=time.time();e,k=frame(t);cv2.imwrite(f'{OUT}/{t:03d}.png',(np.clip(e,0,1)*255+.5).astype(np.uint8),[16,1]);print('F',t,'k',round(k,2),round(time.time()-s_,1),flush=True)

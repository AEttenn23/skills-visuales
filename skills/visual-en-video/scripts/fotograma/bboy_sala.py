import sys;sys.path.insert(0,'/home/claude/bb')
from geo import *;import ctypes as ct
fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));F=ct.c_float
LR=ct.CDLL('/home/claude/ras.so');LT=ct.CDLL('/home/claude/bb/tri.so')
W,H,S=1080,1920,2;lin=lambda x:np.power(np.clip(x,0,None),2.2);enc=lambda x:np.power(np.clip(x,0,1),1/2.2);G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
bg=cv2.imread('/home/claude/fr/full_16.png').astype(np.float32)/255;a=cv2.imread('/home/claude/fr/a_16.png',0).astype(np.float32)/255;a=np.clip((a-.06)/.88,0,1)[...,None]
a=a.copy();FG=cv2.imread('/home/claude/fr/fg_16.png').astype(np.float32)/255
x0_,x1_=84,136;e0,e1=[int(np.argmax(a[600:760,c,0]>.5))+600 for c in(x0_,x1_)]
for c in range(x0_+1,x1_):
    t_=(c-x0_)/(x1_-x0_);ed_=e0*(1-t_)+e1*t_-3*np.sin(np.pi*t_);r_=np.arange(610,730)
    A0_,A1_=[np.interp(r_-ed_+ee_,np.arange(1920),a[:,cc_,0]) for cc_,ee_ in((x0_,e0),(x1_,e1))];a[610:730,c,0]=A0_*(1-t_)+A1_*t_
    for k_ in range(3):
        o_=np.interp(r_-ed_+e0,np.arange(1920),FG[:,x0_,k_])*(1-t_)+np.interp(r_-ed_+e1,np.arange(1920),FG[:,x1_,k_])*t_;w_=np.clip((725-r_)/25,0,1);FG[610:730,c,k_]=o_*w_+FG[610:730,c,k_]*(1-w_)
sg=np.zeros((1920,1080),np.uint8);cv2.fillPoly(sg,[np.int32([[0,0],[192,0],[160,52],[120,140],[50,232],[0,300]])],255);sg=cv2.GaussianBlur(sg.astype(np.float32)/255,(0,0),3)[...,None]
rng=np.random.default_rng(7);pitch=.0095;PL,PT,PB,PR=0.,0.,2.7,3.0
C,R=int((PR-PL)/pitch),int((PB-PT)/pitch)
mm=35
def tvs(nu,nv,sd,lit,dim):
    r_=np.random.default_rng(sd);t=np.zeros((nv,nu,3),np.float32)+np.array([.012,.010,.020]);h_=np.zeros((nv,nu),np.float32);cu_=54;cv=42;v0=0
    while v0<nv:
        u0=-int(r_.integers(0,cu_))
        while u0<nu:
            w_=int(r_.choice([cu_,cu_,int(cu_*1.35),int(cu_*.75)]));a0,a1,b0,b1=max(u0,0),min(u0+w_,nu),v0,min(v0+cv,nv)
            if a1>a0:
                dep=float(r_.uniform(.0,.20));h_[b0:b1,a0:min(a1,nu)-1 if a1-a0>1 else a1]=dep
                y_,x_=np.mgrid[b0:b1,a0:a1].astype(np.float32);X=(x_-(u0+w_*.44))/(w_*.36);Y=(y_-(v0+cv*.5))/(cv*.38);rr=(np.abs(X)**4.5+np.abs(Y)**4.5)
                scr_=np.clip((1-rr)/.10,0,1);k_=r_.random();g=r_.uniform(.55,1.15) if k_<lit else (r_.uniform(.10,.25) if k_<lit+.25 else .012)
                body_=.5+.5*r_.random();t[b0:b1,a0:a1]=(np.array([.022,.018,.034])*body_)
                im_=(1.05-.35*np.clip(X*X+Y*Y,0,1))*(1+.10*np.sin(y_*1.9))*g
                if .012<g and r_.random()<.30:                                   # tele con estatica
                    im_=im_*(.35+1.1*r_.random((b1-b0,a1-a0)));s0=r_.integers(0,max(1,b1-b0-6));im_[s0:s0+5]*=2.2
                t[b0:b1,a0:a1]=t[b0:b1,a0:a1]*(1-scr_[...,None])+(im_*scr_)[...,None]*np.array([.030,.045,1.])
            u0+=w_
        v0+=cv
    red_=t[...,2];hz_=G(red_,8)*.22+G(red_,34)*.42;sm=G(r_.normal(0,1,(nv,nu)).astype(np.float32),26);hz_*=np.clip(1+.6*sm/sm.std(),.15,2.2)
    t=t*1.25+hz_[...,None]*np.array([.05,.045,1.]);t[r_.random((nv,nu))<.0005]=0
    t[::mm]*=.55;t[:,::mm]*=.55
    for _ in range(nv//40):
        q_=r_.integers(0,nv-4);t[q_:q_+r_.integers(1,4)]=np.roll(t[q_],r_.integers(8,50),0)
    return t*dim,h_
wall,wh_=tvs(C,R,21,.42,.62)
z=np.load('/home/claude/bb/fin.npz');P,T=z['P'].astype(np.float32),z['T'].astype(np.int32);P=np.ascontiguousarray(P);T=np.ascontiguousarray(T)
w,hh=W*S,H*S
zc=np.zeros((hh,w),np.float32);pos=np.zeros((hh,w,3),np.float32);LT.tri(fp(P),T.ctypes.data_as(ct.POINTER(ct.c_int)),len(T),F(f*S),F(cx*S),F(cy*S),w,hh,fp(zc),fp(pos))
rel=pos-O.astype(np.float32);cu,cv_,ce=rel@u_.astype(np.float32),rel@v_.astype(np.float32),rel@n.astype(np.float32);on=(zc>0)&(ce>0)
# sombra/oclusion del cuerpo sobre la pantalla y resplandor donde la atraviesa
VP=P-O;pu,pv,pe=VP@u_,VP@v_,VP@n;occ=np.zeros((R,C),np.float32);q=(pe<.45)&(pe>-.1);ii=((pv[q]-PT)/pitch).astype(int),((pu[q]-PL)/pitch).astype(int);g=(ii[0]>=0)&(ii[0]<R)&(ii[1]>=0)&(ii[1]<C);occ[ii[0][g],ii[1][g]]=1;occ=np.clip(G(cv2.dilate(occ,np.ones((5,5))),9)*1.2,0,1)
cut=np.zeros((R,C),np.float32);q=np.abs(pe)<.02;ii=((pv[q]-PT)/pitch).astype(int),((pu[q]-PL)/pitch).astype(int);g=(ii[0]>=0)&(ii[0]<R)&(ii[1]>=0)&(ii[1]<C);cut[ii[0][g],ii[1][g]]=1
near_=np.clip(G(cv2.dilate(occ,np.ones((41,41))),12)*1.3,0,1);wh_=wh_*(1-near_)*.6
print('corte',int(cut.sum()),'fuera',float(pe.max()))
wall*=(1-.75*occ-.25*near_)[...,None];ct_=cv2.dilate(cut,np.ones((3,3)));wall+=(G(ct_,3)*.8+G(ct_,10)*.6)[...,None]*np.array([.10,.09,1.])
out=np.zeros((hh,w,3),np.float32);zb=np.zeros((hh,w),np.float32);em=zb.copy()
def plane(o0,du,dv,nn,t,h_):
    nv,nu=t.shape[:2];ix=np.repeat(np.arange(nu+1),2)[1:-1];iy=np.repeat(np.arange(nv+1),2)[1:-1];cx_=np.repeat(np.arange(nu),2);cy_=np.repeat(np.arange(nv),2)
    gx,gy=np.meshgrid(ix.astype(np.float32),iy.astype(np.float32));e_=h_[cy_][:,cx_]
    P_=np.ascontiguousarray((o0+gx[...,None]*pitch*du+gy[...,None]*pitch*dv+e_[...,None]*nn).astype(np.float32))
    gg=np.ascontiguousarray(np.dstack([gx,gy,gx*0,.55+2.2*e_]).astype(np.float32));t=np.ascontiguousarray(np.clip(t,0,3).astype(np.float32))
    LR.ras(fp(P_),fp(gg),len(ix),len(iy),fp(t),nu,nv,F(pitch),F(f*S),F(cx*S),F(cy*S),w,hh,fp(out),fp(zb),fp(em))
plane(O,u_,v_,n,wall,wh_);Rz=int(2.6/pitch)
t_,h_=tvs(C,Rz,22,.45,.85);plane(O,u_,n,v_,t_,h_)
t_,h_=tvs(C,Rz,23,.2,.30);plane(O+2.7*v_,u_,n,-v_,t_,h_*0)
t_,h_=tvs(Rz,R,24,.35,.55);plane(O,n,v_,u_,t_,h_)
# personaje: render de Cycles + puntos LED proyectados desde la pared, que se estiran al salir
bt=cv2.imread('/home/claude/bb/beauty.png',-1).astype(np.float32)/65535;al=cv2.resize(bt[...,3],(w,hh),interpolation=cv2.INTER_LINEAR)[...,None];rgb=cv2.resize(bt[...,:3],(w,hh),interpolation=cv2.INTER_LINEAR)
rgb=np.where(cv2.imread('/home/claude/bb/beauty.png',-1).max()>0,rgb,rgb)
fz=1-np.clip(cv2.resize(G(bt[...,3],7),(w,hh))*2-1,0,1);rgb=rgb*1.12+(fz*al[...,0])[...,None]*np.array([.03,.025,.65])+np.clip(rgb-.12,0,None)*1.3;lm=rgb.max(2,keepdims=True);rgb=rgb*np.where(lm>.45,(.40+.36*np.tanh((lm-.45)/.5))/np.maximum(lm,1e-4),1)
fu,fv=cu/pitch,cv_/pitch;d=np.hypot(fu-np.floor(fu)-.5,fv-np.floor(fv)-.5);dot=np.clip((.42-d)/.10,0,1)*1.35+.42
dot=np.where(on,dot,1.);amt=.5;dot=1+(dot-1)*amt
band=np.where(np.sin(cv_*61+np.floor(cv_*23)*7)>.985,.7,1);rgb=rgb*(dot*band)[...,None]+np.array([.006,.005,.010])
near=np.exp(-np.clip(ce,0,None)/.035)*on;rgb=rgb+near[...,None]*np.array([.06,.05,.75])
# desgarro: filas desplazadas junto a la pared
rw=np.floor(cv_/pitch/3);jag=(np.sin(rw*12.9898)*43758.5453)%1;kill=on&(ce<.10*jag);al=al*(1-kill[...,None]);al*=on[...,None]|(zc[...,None]==0)
dn=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA)
kk=np.zeros((15,15),np.float32);cv2.line(kk,(2,6),(12,8),1,1);kk/=kk.sum();b=lambda x,s:G(cv2.filter2D(x,-1,kk),s)
ee=dn(np.where(on,ce,0).astype(np.float32))
Lb=lin(bg);amb=cv2.resize(G(cv2.resize(Lb*(1-a),(270,480),interpolation=3),40),(W,H))
pp=lambda u,v:(lambda p:p[:2]/p[2])(K@(O+u*u_+v*v_));qd=lambda g:np.array([pp(PL-g,PT-g),pp(PR,PT-g),pp(PR,PB+g),pp(PL-g,PB+g)])
y,x=np.mgrid[0:H,0:W].astype(np.float32);frm=np.zeros((H,W,1),np.float32);cov=frm+1;scr=b(dn(out),.8)
zz=dn(np.where(zb>0,1/np.maximum(zb,1e-3),6).astype(np.float32));fog=(1-np.exp(-np.clip(zz-1.6,0,None)*.16))[...,None]
o=scr*(1-.5*fog)+fog*np.array([.012,.008,.085])+np.array([.006,.005,.010])
ca=dn((al[...,0]).astype(np.float32))[...,None];cc=dn((rgb*al).astype(np.float32))
sh=b(cv2.warpAffine(ca[...,0],np.float32([[1,0,20],[0,1,16]]),(W,H)),20)[...,None];o*=1-.35*sh
ca,cc=b(ca,1.)[...,None],b(cc,.9);o=o*(1-ca)+cc
# trozos
ys,xs=np.where(on[::2,::2]&(ce[::2,::2]>0));ys,xs=ys*2,xs*2;w_=np.exp(-ce[ys,xs]/.16)+.05;sel=rng.choice(len(ys),int(sys.argv[2]),p=w_/w_.sum());ys,xs=ys[sel],xs[sel];N=len(ys)
dist=rng.exponential(.15,N)+.02;dist=np.where(rng.random(N)<.06,rng.uniform(.3,.9,N),dist);c0=pos[ys,xs]+dist[:,None]*(n+.25*v_*rng.random((N,1))+.35*u_*rng.normal(0,1,(N,1)))+rng.normal(0,.05,(N,3))
sz=pitch*rng.choice([.8,1,2,3],N,p=[.55,.33,.10,.02])*.5;r=rng.normal(size=(N,3));r1=r/np.linalg.norm(r,axis=1,keepdims=True);r2=np.cross(r1,rng.normal(size=(N,3)));r2/=np.linalg.norm(r2,axis=1,keepdims=True)
sx=sz[:,None]*rng.choice([1,1,2.5],(N,1));sy=sz[:,None];q4=np.stack([c0-sx*r1-sy*r2,c0+sx*r1-sy*r2,c0+sx*r1+sy*r2,c0-sx*r1+sy*r2],1).astype(np.float32)
pc=(rgb[ys,xs]*rng.uniform(.8,2.2,(N,1))+np.array([.02,.018,.20])).astype(np.float32);zz=np.maximum(zb,np.where(on,zc,0)).astype(np.float32)
for lo,hi,bl in((1.7,99,.9),(1.2,1.7,2.),(.2,1.2,5.)):
    m_=(c0[:,2]>=lo)&(c0[:,2]<hi);o2=np.zeros((hh,w,3),np.float32);a2=np.zeros((hh,w),np.float32);qq=np.ascontiguousarray(q4[m_]);cq=np.ascontiguousarray(pc[m_])
    if m_.sum():LR.quads(fp(qq),fp(cq),int(m_.sum()),F(f*S),F(cx*S),F(cy*S),w,hh,fp(o2),fp(a2),fp(zz))
    o=o*(1-b(dn(a2),bl)[...,None])+b(dn(o2),bl)
# polvo real de su escena (Polvo y Polvo_B), en el mismo sitio que ocupa alrededor del personaje
dp=[np.load(f'/home/claude/bb/{k_}.npz') for k_ in('Polvo','Polvo_B')];DP=np.concatenate([d_['P'] for d_ in dp]).astype(float);DR=np.sqrt(np.concatenate([d_['S'] for d_ in dp]))*.74
yaw,s_c,u0_,vb_,e_=[float(q_) for q_ in sys.argv[3:8]];D0=place(DP,yaw,s_c,u0_,vb_,e_);ok=(D0[:,2]>.35)&(((D0-O)@n)>.02);D0,DR=D0[ok],DR[ok];print('polvo',len(D0))
kc=place(np.array([[0,0,1.]]),yaw,s_c,u0_,vb_,e_)[0];dc=np.linalg.norm(D0-kc,axis=1);r3=np.random.default_rng(3);lum=r3.gamma(1.6,.6,len(D0))[:,None]
wk=np.exp(-dc/.45)[:,None];dcol=(wk*np.array([.72,.88,.80])*1.5+(1-wk)*np.array([.10,.09,.62])*1.1+.10)*lum
for lo,hi,bl,gn in((1.55,99,.75,1.25),(1.0,1.55,1.7,2.6),(.35,1.0,4.5,7.)):
    m_=(D0[:,2]>=lo)&(D0[:,2]<hi);p_=D0[m_];rd=np.maximum(DR[m_],.8/(f*S)*p_[:,2])[:,None]
    if not len(p_):continue
    X_,Y_=np.array([1.,0,0]),np.array([0,1.,0]);k2=.924*rd,.383*rd
    for (a_,b_) in((k2[0],k2[1]),(k2[1],k2[0])):
        qq=np.ascontiguousarray(np.stack([p_-a_*X_-b_*Y_,p_+a_*X_-b_*Y_,p_+a_*X_+b_*Y_,p_-a_*X_+b_*Y_],1).astype(np.float32));cq=np.ascontiguousarray((dcol[m_]*gn*.95).astype(np.float32));o2=np.zeros((hh,w,3),np.float32);a2=np.zeros((hh,w),np.float32)
        LR.quads(fp(qq),fp(cq),len(p_),F(f*S),F(cx*S),F(cy*S),w,hh,fp(o2),fp(a2),fp(zz));o=o+b(dn(o2),bl)
M_=np.maximum(cov,ca);lit=np.clip(o*M_-.03,0,3);gs=cv2.resize(lit*(1-a),(270,480),interpolation=3).astype(np.float32);gl=sum(cv2.resize(G(gs,s_),(W,H))*q_ for s_,q_ in((2.5,.12),(9,.12),(26,.10),(70,.06)))
gf=cv2.resize(lit,(135,240),interpolation=3).astype(np.float32);sp=cv2.resize(G(cv2.copyMakeBorder(gf,90,90,90,90,cv2.BORDER_CONSTANT),34)[90:-90,90:-90],(W,H))
edge_=G(sg[...,0],14)[...,None];o=o*(1-.55*edge_*(1-sg));o=o*(1-sg)+lin(bg)*(1+sp*2)*sg
ed=cv2.resize(G(cv2.resize(1-a[...,0],(270,480)),9),(W,H));side=np.clip((x-250)/330,0,1)*np.clip(ed*1.7,0,1)**1.5;hc=sp.reshape(-1,3).mean(0);hc=hc/hc.max()
me=lin(FG)*(1+side[...,None]*hc*1.3)+side[...,None]*hc*.10
o=o*(1-a)+me*a+gl*(1-.6*a)
o=o+np.clip(o-.62,0,None).sum(2,keepdims=True)*np.array([.10,.12,.10]);o=np.where(o>.75,.75+.25*np.tanh((o-.75)/.25),o);o=enc(o);g=G(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),.9)[...,None]*2;o+=g*.011*(1-sg)*(1-a)
cv2.imwrite(sys.argv[1],(np.clip(np.nan_to_num(o),0,1)*255+.5).astype(np.uint8),[1,95])

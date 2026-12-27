import cv2,numpy as np,ctypes as ct,sys
L=ct.CDLL('./ras.so');fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));F=ct.c_float
W,H,S=1080,1920,2;SPILL=8.0
lin=lambda x:np.power(np.clip(x,0,None),2.2);enc=lambda x:np.power(np.clip(x,0,1),1/2.2)
bg=cv2.imread('fr/full_16.png').astype(np.float32)/255
a=cv2.imread('fr/a_16.png',0).astype(np.float32)/255;a=np.clip((a-.06)/.88,0,1);a=a[...,None];FG=cv2.imread('fr/fg_16.png').astype(np.float32)/255
x0_,x1_=84,136;e0,e1=[int(np.argmax(a[600:760,c,0]>.5))+600 for c in(x0_,x1_)]
for c in range(x0_+1,x1_):
    t_=(c-x0_)/(x1_-x0_);ed_=e0*(1-t_)+e1*t_-3*np.sin(np.pi*t_);r_=np.arange(610,730)
    A0_,A1_=[np.interp(r_-ed_+ee_,np.arange(1920),a[:,cc_,0]) for cc_,ee_ in((x0_,e0),(x1_,e1))];a[610:730,c,0]=A0_*(1-t_)+A1_*t_
    for k_ in range(3):
        o_=np.interp(r_-ed_+e0,np.arange(1920),FG[:,x0_,k_])*(1-t_)+np.interp(r_-ed_+e1,np.arange(1920),FG[:,x1_,k_])*t_;w_=np.clip((725-r_)/25,0,1);FG[610:730,c,k_]=o_*w_+FG[610:730,c,k_]*(1-w_)
sg=np.zeros((1920,1080),np.uint8);cv2.fillPoly(sg,[np.int32([[0,0],[192,0],[160,52],[120,140],[50,232],[0,300]])],255);sg=cv2.GaussianBlur(sg.astype(np.float32)/255,(0,0),3)[...,None]
f,cx,cy=1500.,540.,960.
Q=np.float32([[300,655],[1150,92],[1540,2041],[535,1709]])
h=cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]),Q)
K=np.array([[f,0,cx],[0,f,cy],[0,0,1]]);B=np.linalg.inv(K)@h;B*=2.7/np.linalg.norm(B[:,1])
n=np.cross(B[:,0],B[:,1]);n/=np.linalg.norm(n);n=-n if n@B[:,2]>0 else n
WW,WH=np.linalg.norm(B[:,0]),2.7
J=int(sys.argv[1]);CX=float(sys.argv[2]);TOP=float(sys.argv[3]);TALL=float(sys.argv[4]);OUTM=float(sys.argv[5])
pitch=.0095;R=int(WH/pitch);C=int(WW*1.25/pitch)
im=cv2.imread(f'fr/v{J}.png').astype(np.float32)/255;D=np.load(f'fr/d{J}.npy')
D[:]=np.where(np.arange(720)[:,None]>690,np.minimum(D,D[690]),D)
facex=float(sys.argv[6])
def tomap(img,w_,h_,cell,border):
    s=TALL/cell/720;x0=CX*WW/cell-facex*s;y0=TOP/cell
    return cv2.warpAffine(img,np.float32([[s,0,x0],[0,s,y0]]),(w_,h_),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderMode=border)
img=cv2.GaussianBlur(im,(0,0),1.2)
col=lin(tomap(img,C,R,pitch,cv2.BORDER_REPLICATE))
PT,PB,PL=-1,9,-1
vc=cv2.VideoCapture('barras.mp4');vc.set(1,100);bar=vc.read()[1][60:660,300:980]
wall=lin(cv2.resize(bar,(C,R),interpolation=cv2.INTER_AREA).astype(np.float32)/255)**1.5*.50
# malla
q=3;mc=pitch/q;mw,mh=C*q,R*q
d=tomap(cv2.GaussianBlur(D,(0,0),2.0),mw,mh,mc,cv2.BORDER_CONSTANT)
t=np.clip((d-float(sys.argv[9]))/(1-float(sys.argv[9])),0,1)
XN=(ug0:=(np.arange(mw)*mc-CX*WW)/(TALL*.31))[None];YN=((np.arange(mh)*mc-TOP)/(TALL*.46))[:,None]
t=t*np.clip((1-np.where(YN<1,np.sqrt(np.abs(XN)**2.2+np.abs(1-YN)**2.2),0))/.03,0,1);prof=OUTM*(.38*np.clip(t/.10,0,1)**.6+.62*np.power(t,1.05))
top=np.clip((np.arange(mh)*mc-TOP)/.10,0,1)[:,None];bot=np.clip((TOP+TALL-np.arange(mh)*mc)/.16,0,1)[:,None]
rng=np.random.default_rng(5)
# dientes de glitch: filas de LED desplazadas en el arranque del volumen
row=np.repeat(rng.normal(0,1,R//4+1),4*q)[:mh];tear=np.where(np.abs(row)>1.5,row*.035,0)[:,None]*(t>.05)*(bot<1)
e=(prof*np.sqrt(top)*(bot*bot*(3-2*bot))+tear).astype(np.float32);e=np.clip(e,0,None)
lumc=lin(cv2.resize(bar,(C,40)).astype(np.float32)/255).mean((0,2));lumc=lumc/lumc.max();bw=9
stp=np.repeat([lumc[i:i+bw].mean() for i in range(0,C,bw)],bw)[:C];lv=np.round(np.clip(stp*1.25+rng.normal(0,.10,C//bw+1).repeat(bw)[:C],0,1)*6)/6*.17
relief=np.repeat(lv,q)[None,:mw].astype(np.float32)
ex=cv2.Sobel(cv2.GaussianBlur(e,(0,0),2.5),cv2.CV_32F,1,0,scale=1/8)/mc;ey=cv2.Sobel(cv2.GaussianBlur(e,(0,0),2.5),cv2.CV_32F,0,1,scale=1/8)/mc
ug,vg=np.meshgrid(np.arange(mw)*mc,np.arange(mh)*mc)
u_,v_=B[:,0]/WW,B[:,1]/WH
dhead=np.hypot((ug-CX*WW)/.62,(vg-TOP-TALL*.42)/.80);RZ=np.clip((dhead-.8)/.35,0,1)
P=(B[:,2]+ug[...,None]*u_+vg[...,None]*v_+(e+relief*np.clip(1-t/.05,0,1)*np.clip(1-e/.05,0,1)*RZ)[...,None]*n).astype(np.float32)
N=-ex[...,None]*u_-ey[...,None]*v_+n;N/=np.linalg.norm(N,axis=2,keepdims=True)
V=-P/np.linalg.norm(P,axis=2,keepdims=True);nv=np.clip((N*V).sum(2),0,1)
key=n*.75-v_*.35-u_*.55;key/=np.linalg.norm(key);kd=np.clip((N*key).sum(2),0,1)
body=np.clip(e/.12,0,1)
rs=np.abs(cv2.Sobel(np.repeat(relief,3,0),cv2.CV_32F,1,0,ksize=1))[1][None]>.004
sh=np.where(rs,.35,1)*(.45+.55*(relief/.17+.15))*(1-body)+body*(.07+1.75*kd**1.9)                                   # volumen: luz modelando la emision
ao=cv2.GaussianBlur(body,(0,0),45);sh*=1-(1-body)*ao*.93                # la pared se apaga alrededor de donde sale
rim=body*np.power(1-nv,3)
# tenido: el borde lleva luz fria propia del visual
shf=sh+rim*1.5;inside=(vg>PT)&(vg<PB)&(ug>PL);shf=np.where(inside|(t>.02)&(e>.02),shf,-1)
G=np.dstack([ug/pitch,vg/pitch,e,shf]).astype(np.float32)
hm=cv2.resize((t>.02).astype(np.float32),(C,R),interpolation=cv2.INTER_AREA)[...,None]
hm=hm*np.clip((TOP+TALL-np.arange(R)*pitch)/.14,0,1)[:,None,None]
base=(col*3.4+4.5*np.clip(col-.22,0,None))*hm+wall*(1-hm)
hw=hm*(cv2.resize(body,(C,R),interpolation=cv2.INTER_AREA)[...,None]);
st=cv2.GaussianBlur(rng.normal(0,1,(R,C)).astype(np.float32),(0,0),sigmaX=.7,sigmaY=14);st=np.clip(st/st.std()*.6+.55,0,2.2)
kdl=cv2.resize(kd.astype(np.float32),(C,R),interpolation=cv2.INTER_AREA);lum=base.max(2);hair=np.clip(1-lum/.05,0,1)*np.clip((TOP+TALL*.36-np.arange(R)*pitch)/.12,0,1)[:,None]
base=base+hw*np.array([.050,.024,.008])*.7+(hw[...,0]*hair*st*kdl**3)[...,None]*np.array([.22,.12,.05])   # negro del pelo: LED encendido al minimo
m=35;mg=rng.normal(1,.05,(R//m+1,C//m+1,1));mg=np.repeat(mg,3,2)*1.0;mg[4,3]*=.06;mg[6,5]*=[1.2,.35,.3];mg[5,2]*=.55
base*=np.repeat(np.repeat(mg,m,0),m,1)[:R,:C]*(1-hm)+hm
seam=np.ones((R,C,1));seam[::m]=.45;seam[:,::m]=.45;base*=seam+(1-seam)*hw
base[rng.random((R,C))<.0006]=0
base=base.astype(np.float32).copy()
w,hh=W*S,H*S
out=np.zeros((hh,w,3),np.float32);zb=np.zeros((hh,w),np.float32);em=np.zeros((hh,w),np.float32)
P=np.ascontiguousarray(P);G=np.ascontiguousarray(G)
L.ras(fp(P),fp(G),mw,mh,fp(base),C,R,F(pitch),F(f*S),F(cx*S),F(cy*S),w,hh,fp(out),fp(zb),fp(em))

def plane(o0,du,dv,nn,Lu,Lv,tex,rel):
    cw,ch=int(Lu/pitch),int(Lv/pitch);tex=np.ascontiguousarray(cv2.resize(tex,(cw,ch),interpolation=cv2.INTER_AREA).astype(np.float32)) if tex.shape[:2]!=(ch,cw) else np.ascontiguousarray(tex.astype(np.float32))
    gx,gy=np.meshgrid(np.arange(cw*2+1)/2,np.arange(0,ch+1,2).astype(np.float32));re=np.append(np.repeat(rel,2),rel[-1])[:cw*2+1]
    pp_=np.ascontiguousarray((o0+gx[...,None]*pitch*du+gy[...,None]*pitch*dv+re[None,:,None]*nn).astype(np.float32))
    shd=(.45+.55*(re/.17+.15))[None]*np.ones_like(gx);g_=np.ascontiguousarray(np.dstack([gx,gy,gx*0,shd]).astype(np.float32))
    L.ras(fp(pp_),fp(g_),cw*2+1,len(gy),fp(tex),cw,ch,F(pitch),F(f*S),F(cx*S),F(cy*S),w,hh,fp(out),fp(zb),fp(em))
def dirt(t,sd):
    r_=np.random.default_rng(sd);hh_,ww_=t.shape[:2];g_=np.repeat(np.repeat(np.repeat(r_.normal(1,.09,(hh_//m+1,ww_//m+1,1)),3,2),m,0),m,1)[:hh_,:ww_]
    for _ in range(max(2,hh_*ww_//45000)):
        a_,b_=r_.integers(0,hh_//m+1),r_.integers(0,ww_//m+1);g_[a_*m:a_*m+m,b_*m:b_*m+m]*=[[.05]*3,[.4]*3,[.5,.9,1.3]][r_.integers(0,3)]
    t=t*g_
    for _ in range(hh_//22):
        k_=r_.integers(0,hh_-5);l_=r_.integers(1,5);t[k_:k_+l_]=np.roll(t[k_:k_+l_],r_.integers(8,60),1)*r_.uniform(.5,1.6)
    sm=cv2.GaussianBlur(r_.normal(0,1,(hh_,ww_)).astype(np.float32),(0,0),28);t=t*np.clip(1+.5*sm/sm.std(),.15,2)[...,None]
    t[::m]*=.35;t[:,::m]*=.35;t[r_.random((hh_,ww_))<.0006]=0;return t
Un,Vn=B[:,0]/WW,B[:,1]/WH;Lz=2.6;Rz=int(Lz/pitch)
topc=wall[5:60].mean(0,keepdims=True);fz=np.linspace(1,.55,Rz)[:,None,None]
ceil=dirt(np.repeat(topc,Rz,0)*fz*1.6,11);plane(B[:,2],Un,n,Vn,C*pitch,Lz,ceil,lv)
floor=dirt(np.repeat(wall[-60:-5].mean(0,keepdims=True),Rz,0)*.35,12);plane(B[:,2]+WH*Vn,Un,n,-Vn,C*pitch,Lz,floor,lv*0)
bk=lin(cv2.resize(vc.read()[1][60:660,200:1080],(int(Lz/pitch),R),interpolation=cv2.INTER_AREA).astype(np.float32)/255)**1.0*.40;plane(B[:,2],n,Vn,Un,Lz,R*pitch,dirt(bk,13),lv[:1].repeat(int(Lz/pitch))*0)
ucrop=1
cov=(zb>0).astype(np.float32)
# recorte del panel por arriba: nada
# trozos del visual que salen hacia el
ys,xs=np.where((body>.6)&(vg>TOP+.25));edge=np.abs(ex)+np.abs(ey);pw=(np.minimum(edge[ys,xs],6)**2*(np.abs(ug[ys,xs]-CX*WW)>.16*TALL)+.004);pw/=pw.sum()
NP=int(sys.argv[7]);k=rng.choice(len(ys),NP,p=pw);ys,xs=ys[k],xs[k]
dist=rng.exponential(.17,NP)+.03;far=rng.random(NP)<.05;dist=np.where(far,rng.uniform(.35,1.0,NP),dist);drift=rng.normal(0,.05,(NP,3))*(dist[:,None]/.15)
c0=P[ys,xs]+dist[:,None]*(n+.15*v_*rng.random((NP,1)))+drift
sz=pitch*rng.choice([.8,1,2,3],NP,p=[.58,.32,.085,.015])*.5
r=rng.normal(size=(NP,3));r1=r/np.linalg.norm(r,axis=1,keepdims=True);r2=np.cross(r1,rng.normal(size=(NP,3)));r2/=np.linalg.norm(r2,axis=1,keepdims=True)
al_=.35+.65*(rng.random((NP,1))<.4);r1=r1*(1-al_)+u_*al_;r2=r2*(1-al_)+v_*al_
sx=sz[:,None]*rng.choice([1,1,1,2.5],(NP,1))
q4=np.stack([c0-sx*r1-sz[:,None]*r2,c0+sx*r1-sz[:,None]*r2,c0+sx*r1+sz[:,None]*r2,c0-sx*r1+sz[:,None]*r2],1).astype(np.float32)
pc=base[ys//q,xs//q]*rng.uniform(.7,2.0,(NP,1))+np.array([.16,.08,.03]);pc=pc.astype(np.float32)
dn=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA)
kk=np.zeros((15,15),np.float32);cv2.line(kk,(2,6),(12,8),1,1);kk/=kk.sum()
b=lambda x,s:cv2.GaussianBlur(cv2.filter2D(x,-1,kk),(0,0),s)
scr=b(dn(out),.8);cv=b(dn(cov),1.1)[...,None];emd=dn(em)
lay=[];z0=np.linalg.norm(c0,axis=1);zq=c0[:,2]
for lo,hi,bl in((1.7,99,.9),(1.25,1.7,2.2),(.2,1.25,5.5)):          # desenfoque por distancia
    s_=(zq>=lo)&(zq<hi);o2=np.zeros_like(out);al=np.zeros((hh,w),np.float32);qq=np.ascontiguousarray(q4[s_]);cc=np.ascontiguousarray(pc[s_])
    L.quads(fp(qq),fp(cc),int(s_.sum()),F(f*S),F(cx*S),F(cy*S),w,hh,fp(o2),fp(al),fp(zb));lay.append((b(dn(o2),bl),b(dn(al),bl)[...,None]))
Lb=lin(bg)*sg+0;y,x=np.mgrid[0:H,0:W].astype(np.float32)
zz=dn(np.where(zb>0,1/np.maximum(zb,1e-3),6).astype(np.float32));fog=(1-np.exp(-np.clip(zz-1.6,0,None)*.16))[...,None]
fr=np.zeros((H,W,1),np.float32)
pl=scr*(1-.55*fog)+fog*np.array([.115,.050,.022])+np.array([.010,.006,.005])
cv=np.ones((H,W,1),np.float32)
for c_,a_ in lay[:2]:pl=pl*(1-np.clip(a_,0,1))+c_
gs=cv2.resize((scr*cv+lay[0][0]+lay[1][0])*(1-a),(270,480),interpolation=3)
gl=sum(cv2.resize(cv2.GaussianBlur(gs,(0,0),s),(W,H))*q_ for s,q_ in((2.5,.12),(9,.13),(26,.13),(70,.07)))
gf=cv2.resize((scr*cv+lay[0][0]+lay[1][0]),(135,240),interpolation=3).astype(np.float32)
sp=cv2.resize(cv2.GaussianBlur(cv2.copyMakeBorder(gf,90,90,90,90,cv2.BORDER_CONSTANT),(0,0),34)[90:-90,90:-90],(W,H))
edge_=cv2.GaussianBlur(sg[...,0],(0,0),14)[...,None]
pl=pl*(1-.55*edge_*(1-sg));pl=pl*(1-sg)+lin(bg)*(1+sp*2)*sg
ed=cv2.resize(cv2.GaussianBlur(cv2.resize(1-a[...,0],(270,480)),(0,0),9),(W,H));side=np.clip((x-250)/330,0,1)*np.clip(ed*1.7,0,1)**1.5
hc=sp.reshape(-1,3).mean(0);hc=hc/hc.max()
me=lin(FG)*(1+side[...,None]*hc*2.2)+side[...,None]*hc*.11
o=pl*(1-a)+me*a+gl*(1-.6*a)
c_,a_=lay[2];ff=1-a*(y<1450)[...,None];c_,a_=c_*ff,a_*ff;o=o*(1-np.clip(a_,0,1))+c_
o=np.where(o>.75,.75+.25*np.tanh((o-.75)/.25),o);o=enc(o)
g=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),.9)[...,None]*2
o+=g*.011*(1-sg)*(1-a)
cv2.imwrite(sys.argv[8],(np.clip(np.nan_to_num(o),0,1)*255+.5).astype(np.uint8),[1,95])

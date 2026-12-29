import cv2,numpy as np,sys
W,H=1080,1920;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
lin=lambda x:np.power(np.clip(x,0,None),2.2);enc=lambda x:np.power(np.clip(x,0,1),1/2.2)
def big(x,s,k=8):
    q=cv2.resize(x,(W//k,H//k),interpolation=cv2.INTER_AREA);p=int(3*s/k)+2;return cv2.resize(G(cv2.copyMakeBorder(q,p,p,p,p,cv2.BORDER_REPLICATE),s/k)[p:-p,p:-p],(W,H),interpolation=cv2.INTER_CUBIC)
kind,out=sys.argv[1],sys.argv[2];z=np.load('fr/lay_e.npz' if kind=='b' else f'fr/lay_{kind}.npz');I,Z,E,sg,a,FG=[z[k].astype(np.float32) for k in('I','Z','E','sg','a','FG')];FC,FA=z['FC'],z['FA'];a=cv2.imread('fr/a_n2.png',0).astype(np.float32)[...,None]/255;ST=np.zeros((H,W,1),np.float32)
y,x=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(4)
V=kind=='v';hero=G(np.clip(E/.06,0,1),2)
# ---- interior: jerarquia de luz. el protagonista emite, la sala cae a negro
fall=np.exp(-np.hypot((x-830)/620,(y-760)/760)**2*.9)
dark=(.16+.62*fall) if V else (.20+.55*fall)
room=I*dark[...,None];lI=I.max(2,keepdims=True);S=I*(.62 if V else .60)*(1/(1+lI*(.55 if V else .45)))*(1.02 if V else 1.05);S=S*(np.array([1.,1.10,.80]) if V else 1.);S=S+(S-np.dstack([G(S[...,q],6) for q in range(3)]))*.35;J=room*(1-hero[...,None])+S*hero[...,None]
J=J*1.12-.006;J=np.clip(J,0,None)
# foco en el protagonista: lo lejano y lo muy cercano se va
zf=1.95 if V else 1.7;coc=np.clip(np.abs(1/np.maximum(Z,.3)-1/zf)*26-1.0,0,11)*(1-hero*.92);coc=G(coc.astype(np.float32),5)
lv=[0,2.2,5,10];st=[J]+[G(J.astype(np.float32),s) for s in lv[1:]];D=np.zeros_like(J)
for k in range(3):
    t=np.clip((coc-lv[k])/(lv[k+1]-lv[k]),0,1)[...,None];s_=(coc>=lv[k])&((coc<lv[k+1])|(k==2));D[s_]=(st[k]*(1-t)+st[k+1]*t)[s_]
J=D
# haces: la emision atraviesa el humo hacia el exterior
src=np.clip(J-.10,0,None);q=cv2.resize(src,(W//4,H//4),interpolation=cv2.INTER_AREA);c0=(1010/4,700/4) if V else (960/4,820/4);acc=np.zeros_like(q);wt=0
for i in range(36):
    sc=1+i*.045;w_=.93**i;acc+=w_*cv2.warpAffine(q,np.float32([[sc,0,c0[0]*(1-sc)],[0,sc,c0[1]*(1-sc)]]),(W//4,H//4));wt+=w_
ray=cv2.resize(G(acc/wt,2.5),(W,H),interpolation=cv2.INTER_CUBIC);sm=sum(cv2.resize(G(rng.normal(0,1,(H//8,W//8)).astype(np.float32),s),(W,H),interpolation=cv2.INTER_CUBIC)*g for s,g in((26,1),(11,.5)));sm=np.clip(1+.55*sm/sm.std(),.2,2.2)[...,None]
fogc=big(J.astype(np.float32),190);J=J+ray*sm*(.40 if V else .30)+fogc*sm*.10
# color de la luz que llega a el
wv=np.exp(-np.hypot((x-800)/420,(y-820)/520)**2)[...,None];Lc=(J*wv).sum((0,1))/wv.sum();Lc=Lc/Lc.max();Tc=J[60:520].mean((0,1));Tc=Tc/Tc.max();print('luz',Lc,Tc)
# ---- el: textura desde la luz lineal del HDR, volumen estimado y luces nuevas
SC=np.load('fr/scene.npy');al=a[...,0];Y=SC@np.array([.2627,.678,.0593],np.float32);er=cv2.erode(al,np.ones((5,5)))
def nb(v,s,k=4):
    kk=1 if s<8 else 2 if s<16 else k
    return big((v*er).astype(np.float32),s,kk)/np.maximum(big(er,s,kk),.02)
Yi=np.where((er>.6)|((y<985)&(x>470)&(al>.12)),Y,nb(Y,6));lg=lambda v:np.log(np.maximum(v,1e-4))
d1=lg(Yi)-lg(nb(Yi,16));d2_=lg(nb(Yi,3))-lg(nb(Yi,60));hg=lg(Yi)-lg(nb(Yi,7))
face=np.zeros((H,W),np.uint8);cv2.fillPoly(face,[np.int32([[70,1010],[180,1040],[330,1060],[455,1040],[455,930],[570,900],[575,1200],[535,1300],[500,1450],[330,1400],[120,1290],[0,1260],[0,1080]])],255);face=G(face.astype(np.float32)/255,14)*al
hair=G(np.clip((1035-y)/70,0,1)*(1-face),7)*al;hair=np.clip(hair*1.15,0,1);jac=np.clip((y-1470)/60,0,1)*al;col_=np.clip(1-face-hair-jac,0,1)*al
det=np.exp(np.clip(d2_*(.95*face+1.0*hair+1.15*jac+1.0*col_)+d1*(.55*face+.7*hair+.7*jac+.35*col_),-2.2,1.25))
OR=cv2.imread('fr/full_16.png').astype(np.float32)/255;oc=lin(OR);oY=np.maximum(oc@np.array([.0722,.7152,.2126],np.float32),2e-3)[...,None];own=np.clip(oc/oY,0,3.6)
skin=np.array([.60,.86,1.58],np.float32);hc_=np.array([.84,.96,1.16],np.float32);cl_=np.array([.72,.95,1.25],np.float32);jc_=np.array([.40,.24,3.3],np.float32) if V else np.array([.22,.32,3.1],np.float32)
f3,h3,j3,c3=[q[...,None] for q in(face,hair,jac,col_)]
chroma=f3*skin+h3*hc_+j3*jc_+c3*(cl_*.6+own*.4)
alb=chroma*(face*.40+hair*.062+jac*.17+col_*.36)[...,None]
# volumen
db,df=np.load('fr/me_d.npy').astype(np.float32),np.load('fr/me_d2.npy').astype(np.float32)
wf=G(((x>330)&(y>930)&(y<1470)).astype(np.float32),22);dd=db*(1-wf)+df*wf;dd=np.where(er>.6,dd,nb(dd,8));dd=nb(dd,3.5)
gx=cv2.Sobel(dd,cv2.CV_32F,1,0,ksize=5,scale=1/128);gy=cv2.Sobel(dd,cv2.CV_32F,0,1,ksize=5,scale=1/128)
pad=cv2.copyMakeBorder((al>.5).astype(np.uint8),0,200,200,0,cv2.BORDER_REPLICATE);dt=cv2.distanceTransform(pad,cv2.DIST_L2,5)[:H,200:]
def dome(r,s):
    q=np.sqrt(np.clip(1-(1-np.clip(dt/r,0,1))**2,0,1))*r;q=G(q,s);return cv2.Sobel(q,cv2.CV_32F,1,0,ksize=3,scale=1/8),cv2.Sobel(q,cv2.CV_32F,0,1,ksize=3,scale=1/8)
ax,ay=dome(105.,17);bx,by=dome(46.,3);hw=hair
nx=-gx*330*(1-.6*hw)-ax*(.25+1.0*hw)-bx*.55;ny=-gy*330*(1-.6*hw)-ay*(.15+1.0*hw)-by*.45
N=np.dstack([nx,ny,np.ones_like(nx)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
sd=G(np.minimum(dt,95.),15);ox=-cv2.Sobel(sd,cv2.CV_32F,1,0,ksize=3,scale=1/8);oy=-cv2.Sobel(sd,cv2.CV_32F,0,1,ksize=3,scale=1/8);on_=np.maximum(np.hypot(ox,oy),.15);ox/=on_;oy/=on_   # hacia fuera
def L(v,p=1.,wrap=0.):
    v=np.array(v,np.float32);v/=np.linalg.norm(v);return np.clip((N@v+wrap)/(1+wrap),0,1)**p
near=np.exp(-((y-900)/820)**2)
Lc=np.array([1.,.43,.11]) if V else np.array([.17,.20,1.]);Lh=np.array([1.,.72,.44]) if V else np.array([.50,.50,1.]);Wr=np.array([1.,.97,.93]) if V else np.array([.93,.94,1.]);Tc_=Tc*.9+.1;Rc=np.array([.10,.10,1.])
# principal: tres escalones (filo, medio tono, terminador) modulados por la forma real
key=L((.90,-.22,-.22),1.55)*near;mid=L((.80,-.28,.30),2.6)*near*np.clip((x-200)/330,0,1)
gz=np.clip(1-N[...,2],0,1)**2.0*np.clip(N[...,0]*.85-N[...,1]*.45,0,1)*near
side=np.clip(ox*.80-oy*.60,0,1);topo=np.clip(-oy,0,1)
filo=np.exp(-dt/7.)*side*near;ancho=np.exp(-dt/26.)*side*near
sh=np.exp(np.clip(d2_,-1.6,.6)*1.0)
K=(key*2.35+mid*.24)*det**1.12
# cara iluminada: contraste de forma y rampa de tonos segun cuanta luz recibe
macro=np.exp(np.clip(lg(nb(Yi,9))-lg(nb(Yi,75)),-1.3,.9)*(1.0*face+.55*jac+.4*col_))
fr_=1-.52*np.exp(-(((x-512)/60)**2+((y-1000)/66)**2)**1.6);Kf=fr_*(key*(1.30 if V else 1.5)+mid*.22)*det**(1.25 if V else 1.45)*macro
if not V:   # medio a contraluz: en la cara la luz solo roza el borde y se apaga enseguida hacia dentro
    gr=L((.90,-.16,-.66),1.35)*near;pen=np.exp(-dt/58.)
    Kc=fr_*(gr*1.05+L((.93,-.16,-.22),1.5)*near*pen*.34+mid*.075)*det**1.35*macro
    Kf=Kf*(1-face)*(1-.30*np.clip(col_,0,1))+Kc*face
r0=np.clip(Kf/1.7,0,1)[...,None];lo=np.array([1.,.26,.05]) if V else np.array([.10,.045,1.]);md=np.array([1.,.46,.13]) if V else np.array([.12,.25,1.]);hi_=np.array([1.,.64,.32]) if V else np.array([.46,.60,1.])
t1=np.clip(r0/.42,0,1);t2=np.clip((r0-.42)/.58,0,1);t2=t2*t2*(3-2*t2);ramp=(lo*(1-t1)+md*t1)*(1-t2)+hi_*t2
ill=Kf[...,None]*ramp+((gz*1.5*sh+ancho*.35)*(1-(0 if V else .55)*face))[...,None]*Lh*det[...,None]
ill+=(L((.10,-.92,-.42),1.5)*.22*det)[...,None]*Tc_+(L((-.62,-.55,.55),1.5)*np.exp(-((y-700)/900)**2)*.028*det)[...,None]*Rc+(det*.0075)[...,None]*(Tc_*.8+.2)
M=alb*ill
# pelo a contraluz: brillo hebra a hebra en todo el arco que mira al visual
st_h=np.exp(np.clip(hg*3.0+d1*1.2,-2.6,1.45));rg=np.clip((x-150)/260,0,1);arc=np.exp(-dt/40.)*side*.62*(.25+.75*rg)+np.exp(-dt/13.)*side**.7*(.45+.75*rg)
M+=(hair*arc*near*st_h*(.118 if V else .110))[...,None]*(Lh*.65+Lc*.35)
# filo coherente con las luces
sm_=lambda v,p,q:np.clip((v-p)/(q-p),0,1)**2*(3-2*np.clip((v-p)/(q-p),0,1))
wh=sm_(ox*.93-oy*.37,.12,.62);lej=sm_(y,1520,1800)[...,None];Wf=Wr*(1-lej)+np.array([.20,.19,1.])*lej          # 1 = mira al visual
tx=np.clip(st_h*hair+(.6+.4*sh)*(1-hair),.35,1.8);dd_=np.maximum(dt-1,0)
hb=np.exp(-dd_/2.4)*1.45+np.exp(-dd_/7.)*.22
M+=(hb*wh*(.72+.28*np.clip(tx,0,1.4)))[...,None]*Wf*(1-.45*lej)
red_=np.array([.10,.085,1.]) if not V else np.array([1.,.40,.12])
up=np.clip(-oy*.9+.15,0,1);hr=(np.exp(-dd_/9.)*.20+np.exp(-dd_/26.)*.085)*tx
M+=(hr*(1-wh)*(.35+.65*up)*(1-.35*sm_(y,1560,1880)))[...,None]*red_
# reflejos blancos: piel humeda donde la normal devuelve la luz, rota por el poro real
hv=np.array([.62,-.24,.75],np.float32);hv/=np.linalg.norm(hv);nh=np.clip(N@hv,0,1);por=np.exp(np.clip(hg*2.2+d1*1.6,-2,1.3))
pk=np.clip((d1*1.25+d2_*.55)-.05,0,.6)/.6
spec=(nh**38*.24*por+pk**1.4*.50*np.clip(K*1.1,0,1)*fr_)*face*np.clip((x-330)/110,0,1)*near*(1. if V else .55)
spec+=(pk**1.5*.16*np.clip(K,0,1))*(jac+col_)
M+=spec[...,None]*Wr
eye=np.exp(-(((x-300)/40)**2+((y-1107)/26)**2)*1.2);M+=np.clip(oc-.22,0,1)*eye[...,None]*.45*Lh
mm_=M.max(2,keepdims=True);M=M*np.where(mm_>.30,(.36+.50*np.tanh((mm_-.36)/.62))/np.maximum(mm_,1e-4),1);Lc_=Lh
# ---- montaje: letrero desenfocado, envoltura de luz, trozos delante
SG=lin(cv2.imread('fr/full_16.png').astype(np.float32)/255);sgb=G(sg[...,0],7)[...,None];SGb=G(SG*sg,7)/np.maximum(sgb,.05);J=J*(1-sgb)+SGb*sgb*.42
wrap=(big((J*(1-a)).astype(np.float32),16,2)*1.3)*np.clip(1-big(al,9,2),0,1)[...,None]*a
do_=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5);nr_=np.exp(-do_/95.)[...,None]
Jb=np.dstack([big(np.minimum(J[...,q_],.6).astype(np.float32),75,4) for q_ in range(3)]);J=J+np.clip(Jb*1.25+np.array([.010,.008,.075])*(0 if V else 1)-J,0,None)*nr_*.92*(1-hero[...,None] if hero.ndim==2 else 1-hero)
o=J*(1-a)+(M+wrap*.35)*a;o=o*(1-ST*.55)+ST*(Lc_*(.36 if V else .30)+.02)*np.clip(1.15-a,0,1)
far=ray*sm*.035+fogc*sm*.012;o=o+far*a                         # aire entre camara y el
ff=1-a*(y<1450)[...,None];o=o*(1-FA*ff)+FC*ff*.8
# ---- optica y etalonaje
hi=np.clip(o-.30,0,None).astype(np.float32);bl=G(hi,3)*.08+G(hi,11)*.07+big(hi,45)*.08+big(hi,130)*.05
hal=big(hi@np.array([.3,.4,.3],np.float32),16,2)[...,None]*np.array([.02,.03,.16])*.7
st_=cv2.resize(np.clip(hi-.28,0,None),(W//4,H//4),interpolation=cv2.INTER_AREA);st_=cv2.resize(cv2.GaussianBlur(st_,(0,0),sigmaX=75,sigmaY=.8),(W,H))*np.array([1,.75,.45])*.10
o=o+bl+hal+st_
vg=1-.42*np.clip(np.hypot((x-600)/900,(y-900)/1250),0,1.3)**2.4;o=o*vg[...,None]
o=o*(1.30 if V else 1.35);lm=o.max(2,keepdims=True);o=o+np.clip(lm-.8,0,None)*np.array([.12,.12,.12]);o=o*(1+o/9.)/(1+o)*1.25   # hombro filmico
e=enc(o);e=e+.10*(e-.32)*np.clip(e*(1-e)*4,0,1);sh_=np.clip(1-e.max(2,keepdims=True)/.35,0,1);e=e*.975+np.array([.022,.016,.012])*sh_*.35+.002
# aberracion leve en bordes y grano comun
np.save(out+'.npy',e.astype(np.float32)) if 0 else None
Mg=lambda s:cv2.warpAffine(e[...,k_],np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
ch=[];
for k_,s in((0,1.0012),(1,1.),(2,.9988)):ch.append(Mg(s))
e=np.dstack(ch);g=G(rng.normal(0,1,(H,W)).astype(np.float32),.9)*2;gc=np.dstack([G(rng.normal(0,1,(H,W)).astype(np.float32),1.1)*2 for _ in range(3)]);lum=e.mean(2);e=e+((g[...,None]*.013+gc*.005)*(.45+1.2*np.sqrt(np.clip(lum*(1-lum),0,1)))[...,None])
cv2.imwrite(out,(np.clip(e,0,1)*255+.5).astype(np.uint8),[1,95])

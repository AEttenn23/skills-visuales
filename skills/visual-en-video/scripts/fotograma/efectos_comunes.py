import cv2,numpy as np,sys
# capa comun: k=0 sin efecto (calle), k=1 visual a pleno. En video k sigue cuanto visual se ve en cuadro
src,out,k,hue=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4];BL=float(sys.argv[5])
W,H=1080,1920;G=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s);rng=np.random.default_rng(12)
def big(x,s,q=8):
    v=cv2.resize(x,(W//q,H//q),interpolation=cv2.INTER_AREA);p=int(3*s/q)+2;return cv2.resize(G(cv2.copyMakeBorder(v,p,p,p,p,cv2.BORDER_REPLICATE),s/q)[p:-p,p:-p],(W,H),interpolation=cv2.INTER_CUBIC)
i=np.power(cv2.imread(src).astype(np.float32)/255,2.2);a=cv2.imread('fr/a_n2.png',0).astype(np.float32)[...,None]/255;y,x=np.mgrid[0:H,0:W].astype(np.float32)
i=.82*i+.18*np.dstack([G(i[...,c],1.0) for c in range(3)])                          # misma nitidez para todo
# bloom por capas: solo florece lo que emite o recibe luz fuerte; umbral suave, y el color se queda en el halo
def pas(v,t,n):
    m=v.max(2,keepdims=True);return v*np.clip((m-t)/n,0,1)**1.5
src_=pas(i,.16,.45);fg=pas(i,.30,.5)*a;B0=src_*(1-a)+fg*.75
blo=G(B0,3)*.20+G(B0,9)*.22+G(B0,24)*.24+big(B0,60,4)*.30+big(B0,150)*.34
blo=blo*np.array([.92,.92,1.06] if hue=='r' else [1.06,1.,.92])
o=1-(1-np.clip(i,0,1.5)*.98)*(1-np.clip(blo*k*BL,0,.92))      # en pantalla: suma sin quemar
o=np.where(np.isfinite(o),o,i)
# rayos: la luz del visual atraviesa el humo y el la corta con su silueta
FX=float(sys.argv[6]) if len(sys.argv)>6 else 1.
q=cv2.resize(pas(i,.13,.35)*(1-a),(W//4,H//4),interpolation=cv2.INTER_AREA);oc=cv2.resize(1-a[...,0],(W//4,H//4),interpolation=cv2.INTER_AREA);cxy=(845/4,600/4)
ac=np.zeros_like(q);sw=0;tr=np.ones_like(oc)
for n_ in range(64):
    sc=1+n_*.030;M_=np.float32([[1/sc,0,cxy[0]*(1-1/sc)],[0,1/sc,cxy[1]*(1-1/sc)]])
    ac+=.965**n_*cv2.warpAffine(q,M_,(W//4,H//4),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP);sw+=.965**n_
an=np.arctan2(y-600,x-845);nr=np.random.default_rng(5);ph=nr.uniform(0,6.28,9);fr_=nr.integers(5,46,9);st=sum(np.sin(an*f_+p_)/(1+f_*.03) for f_,p_ in zip(fr_,ph));st=np.clip(.75+.38*st/st.std(),.05,2.3)
ray=cv2.resize(G(ac/sw,1.6),(W,H),interpolation=cv2.INTER_CUBIC);dist=np.hypot(x-845,y-600);ray*=(st*np.clip(dist/160,0,1))[...,None]
pass
# destello horizontal en lo mas brillante
hh_=np.clip(i*(1-a)-.42,0,None).astype(np.float32);sk=cv2.resize(cv2.GaussianBlur(cv2.resize(hh_,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),sigmaX=62,sigmaY=.55),(W,H));sk+=.5*cv2.resize(cv2.GaussianBlur(cv2.resize(hh_,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),sigmaX=16,sigmaY=.5),(W,H))
o=o+sk@np.array([.3,.4,.3],np.float32)[...,None][:, :1]*np.array([.75,.55,1.])*k*FX*1.5
# aire comun: humo tambien delante de el, mas denso hacia el visual
sm=sum(cv2.resize(G(rng.normal(0,1,(H//8,W//8)),s),(W,H),interpolation=cv2.INTER_CUBIC)*g/s_ for s,g,s_ in((30,1,.0094),(12,.5,.0235)));sm=(sm-sm.mean())/sm.std();sm=np.clip(1+.6*sm,.1,2.4)
air=big(i,240);air=air/max(float(air.max()),1e-3);col=np.array([.16,.13,1.]) if hue=='r' else np.array([1.,.42,.14]);den=np.clip((x-120)/900,0,1)*np.exp(-((y-900)/900)**2)
o=o+(sm*(.007+.040*den)*FX)[...,None]*(col*.75+air*.25)*k
# barrido de refresco del LED captado por el movil: bandas suaves que cruzan tambien su ropa y su cara
band=1+.075*FX*1.5*np.sin(y/H*2*np.pi*5.2+.6+x/W*.25)+.03*FX*1.5*np.sin(y/H*2*np.pi*10.4+1.9);o=o*(1+(band[...,None]-1)*k)
# polvo iluminado por delante de el, desenfocado
D=np.zeros((H,W,3),np.float32)
for n,r0,r1,b,s in((130,1.,2.0,.55,.9),(34,2.5,5.,.34,2.2),(9,8,15,.13,5.)):
    L=np.zeros((H,W,3),np.float32)
    for _ in range(n):
        px,py=rng.uniform(0,W),rng.uniform(250,H);r=rng.uniform(r0,r1);lit=np.exp(-((px-860)/620)**2-((py-860)/760)**2)
        if s>4 and 60<px<560 and 950<py<1420:continue
        c=(np.array([.80,.82,1.]) if hue=='r' else np.array([1.,.92,.80]))*b*rng.uniform(.3,1)*lit
        cv2.circle(L,(int(px*8),int(py*8)),int(r*8),[float(q) for q in c],-1,cv2.LINE_AA,3)
    D+=G(L,s)
o=o+D*k*.9*FX*(1-.8*a)
# etalonaje compartido: mismos negros, mismo hombro, separacion de tono solo en sombras
Y=o@np.array([.0722,.7152,.2126],np.float32);sh=np.exp(-Y/.045)[...,None];o=o+sh*(np.array([.0030,.0012,.0030]) if hue=='r' else np.array([.0060,.0036,.0022]))*k
e=np.power(np.clip(o/(1+o*.18)*1.22,0,1),1/2.2);e=np.clip(e+.06*k*(e-.36)*np.clip(e*(1-e)*4,0,1),0,1)
# optica comun: aberracion radial, viñeta, grano
r=np.hypot((x-W/2)/(W/2),(y-H/2)/(H/2));c=[]
for q,s in((0,1.0018),(1,1.),(2,.9982)):
    s=1+(s-1)*k;c.append(cv2.warpAffine(e[...,q].astype(np.float32),np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]),(W,H),borderMode=cv2.BORDER_REPLICATE))
ca=np.dstack(c);w=np.clip((r-.45)/.6,0,1)[...,None]*(1-np.clip(G(cv2.dilate(a[...,0],np.ones((61,61))),14),0,1))[...,None];e=e*(1-w)+ca*w;e*=1-.20*k*np.clip(r-.55,0,1)[...,None]
gr=G(rng.normal(0,1,(H,W)),.8)*1.9;gc=np.dstack([G(rng.normal(0,1,(H,W)),1.0)*1.9 for _ in range(3)]);lu=np.sqrt(np.clip(e.mean(2)*(1-e.mean(2)),0,1));e=e+(gr[...,None]*.020+gc*.009)*(.35+1.1*lu)[...,None]
cv2.imwrite(out,(np.clip(e,0,1)*255+.5).astype(np.uint8),[1,95])

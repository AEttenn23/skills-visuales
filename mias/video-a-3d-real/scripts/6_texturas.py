#!/usr/bin/env python3
"""6_texturas.py [luz] [hornear] [unir] [limpiar] [exportar]   (sin argumentos: todo)
luz: separa mancha de linterna + ganancia por fotograma | hornear: cada tramo en alta | unir: costuras | limpiar: hormigon uniforme | exportar: tex/*.jpg y cam.json
Tras tocar solo "costuras" basta con: unir limpiar exportar"""
import time
from comun import *
fases=sys.argv[1:] or ['luz','hornear','unir','limpiar','exportar']; pn=paneles(); os.makedirs('out/tex',exist_ok=True)
Hpx=[int(round(p[0]*S)) for p in pn]+[NH]; PPM=S*1.034   # px por ~metro, para anchos de filtro
def panel(m,ba,p):
    z0,bs,bd,bh=ba;t0,L,d0,h0,dd,dh,nn=p;Nn=bd*nn[0]+bh*nn[1];return z0+bd*d0+bh*h0,bs,bd*dd+bh*dh,Nn/np.linalg.norm(Nn)
def geoc(R,t,O2,bs,Yv,Nn,gs,gt,sc):
    x,y,z=proj(R,t,O2,bs,Yv,gs,gt);V=(-R.T@t)-(O2+bs*gs[None,:,None]+Yv*gt[:,None,None]);D=np.linalg.norm(V,axis=2);return x,y,z,(V@Nn)/D,D/sc
def luz():
    s_=24;sg=np.arange(0,NM*PASO,1/s_);tg=np.arange(0,TT,1/s_);H,Wd=len(tg),len(sg);idx,cell,val,img,wt,names=[],[],[],[],[],[];gx,gy=max(8,W0//60),max(8,H0//60)
    for si,s in enumerate(LADOS):
        for k,pi in tramos(s):
            m=Mod(s,k,pi);ba=m.basis();mo=motion(m.cs,m.O,m.n,m.sc)
            for f,R,t in m.cs:
                im=(cv2.resize(lin(f),None,fx=.25,fy=.25,interpolation=3).astype(np.float32)/255)**2.2;II=[]
                for p in pn:
                    r=np.nonzero((tg>=p[0])&(tg<p[0]+p[1]))[0];x,y,z,c,D=geoc(R,t,*panel(m,ba,p),sg,tg[r]-p[0],m.sc);ok=dentro(x,y,10)&(z>0)&(c>.12)&(D<5);i,j=np.nonzero(ok)
                    if len(i): II.append(np.c_[(si*H+r[i])*Wd+j,x[ok],y[ok],c[ok],D[ok]])
                if not II: continue
                q=np.concatenate(II)
                if len(q)<60: continue
                co=cv2.remap(im,np.float32(q[:,1]/4-.4)[None],np.float32(q[:,2]/4-.4)[None],1)[0];q=q[co.max(1)>1e-3];co=co[co.max(1)>1e-3]
                idx.append(q[:,0].astype(np.int64));cell.append(np.clip((q[:,2]*gy/H0).astype(int),0,gy-1)*gx+np.clip((q[:,1]*gx/W0).astype(int),0,gx-1));val.append(np.c_[np.log(np.maximum(co,2e-3)),np.log(q[:,3]),np.log(q[:,4])].astype(np.float32));img.append(np.full(len(q),len(names)));wt.append(np.full(len(q),1/(1+(mo[f]/25)**2)));names.append((s,k,f))
    idx,cell,val,img,wt=map(np.concatenate,(idx,cell,val,img,wt));al,be=.6,-.5;n=len(names);NN=len(LADOS)*H*Wd;Tm=np.zeros((gx*gy,3));G=np.zeros((n,3));L=val[:,:3].astype(float);geo=(al*val[:,3]+be*val[:,4])[:,None]
    def mean(k,n,v,w,reg=0): q=np.bincount(k,w,n)+reg+1e-9;return np.stack([np.bincount(k,w*v[:,c],n)/q for c in range(3)],1)
    for it in range(40):
        rho=mean(idx,NN,L-Tm[cell]-G[img]-geo,wt);e=L-geo-rho[idx];rob=wt/(1+(np.abs(e-Tm[cell]-G[img]).mean(1)/.35)**2)
        Tm=cv2.GaussianBlur(mean(cell,gx*gy,e-G[img],rob,50).reshape(gy,gx,3),(0,0),1.);Tm=(Tm-Tm[gy//2-2:gy//2+3,gx//2-2:gx//2+2].mean((0,1))).reshape(-1,3);G=mean(img,n,e-Tm[cell],rob,200);G-=np.median(G,0)
    print('luz: residuo',np.abs(e-Tm[cell]-G[img]).mean().round(3));pickle.dump((Tm.reshape(gy,gx,3),dict(zip(names,G)),al,be),open('luz.pkl','wb'))
def hornear():
    T,Gd,al,be=pickle.load(open('luz.pkl','rb'));iT=np.exp(-cv2.resize(T.astype(np.float32),(W0,H0),interpolation=cv2.INTER_CUBIC));lut=((np.arange(256)/255.)**2.2).astype(np.float32);q=16
    for s in LADOS:
        for i,tr in enumerate(CFG['muros'][s]['tramos']):
            t0_=time.time();m=Mod(s,tr['k'],tr['pi']);ba=m.basis();mo=motion(m.cs,m.O,m.n,m.sc);x0,x1=int(tr['hornear'][0]*PM),int(tr['hornear'][1]*PM);Wd=x1-x0
            A=np.zeros((NH,Wd,3),np.float32);aw=np.zeros((NH,Wd),np.float32);B=np.zeros_like(A);bw=np.zeros_like(aw);Q=np.zeros_like(aw)
            for f,R,t in m.cs:
                if (s,m.k,f) not in Gd: continue
                src=None
                for pj,p in enumerate(pn):
                    r0,r1=Hpx[pj],Hpx[pj+1];hh=r1-r0;gs=(x0+np.arange(0,Wd+q,q)+.5)/S;gt=(np.arange(0,hh+q,q)+.5)/S;x,y,z,c,D=geoc(R,t,*panel(m,ba,p),gs,gt,m.sc);r=np.hypot(x-CX,y-CY)/E0
                    w=np.nan_to_num(np.where((z>0)&(c>.1)&(D<8)&dentro(x,y,12),np.exp(-(r/750)**2)*np.maximum(c,0)/D**2,0))/(1+(mo[f]/12)**2);cc=np.nonzero(w.max(0)>1e-6)[0]
                    if len(cc)<2: continue
                    c0,c1=max(0,cc[0]-1),min(len(gs)-1,cc[-1]+1);a0,a1=c0*q,min(c1*q,Wd)
                    if a1-a0<32: continue
                    X=(np.arange(a1-a0,dtype=np.float32)/q)[None].repeat(hh,0);Y=(np.arange(hh,dtype=np.float32)/q)[:,None].repeat(a1-a0,1);up=lambda M:cv2.remap(np.nan_to_num(M[:,c0:c1+1],nan=-50,posinf=-50,neginf=-50).astype(np.float32),X,Y,1,borderMode=1)
                    if src is None: src=lut[lin(f)]*iT*np.exp(-Gd[(s,m.k,f)]).astype(np.float32)
                    px,py=up(x),up(y);wu=up(w)*np.clip(np.minimum(np.minimum(px-8,W0-8-px),np.minimum(py-8,H0-8-py))/60,0,1);im=np.maximum(cv2.remap(src,px,py,2,borderMode=1)*up(np.maximum(c,.1)**-al*D**-be)[...,None],0)**.4545
                    lo=cv2.resize(cv2.GaussianBlur(cv2.resize(im,None,fx=.125,fy=.125,interpolation=3),(0,0),5),(a1-a0,hh));sl=(slice(r0,r1),slice(a0,a1));A[sl]+=lo*wu[...,None];aw[sl]+=wu;wh=(wu*30)**6;B[sl]+=(im-lo)*wh[...,None];bw[sl]+=wh;Q[sl]=np.maximum(Q[sl],wu)
            np.savez(f'bk_{s}{i}.npz',x0=x0,o=np.clip((A/(aw[...,None]+1e-9)+B/(bw[...,None]+1e-20))*16320,0,65535).astype(np.uint16),Q=Q.astype(np.float16));print('horneado',s,tr['k'],round(time.time()-t0_),'s',flush=True)
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); r8=lambda I:cv2.resize(I,None,fx=.125,fy=.125,interpolation=3)
def unir():
    def valid(Q): return cv2.erode((Q>3e-4).astype(np.uint8),np.ones((25,25),np.uint8),borderValue=1)
    def fill(I,v):
        m=(r8(v.astype(np.float32))>.99).astype(np.float32);s_=r8(I)*m[...,None];acc=np.zeros_like(s_);w=np.zeros_like(m)
        for g in (3,10,30,90): e=10.**-(g/6);acc+=cv2.GaussianBlur(s_,(0,0),g)*e;w+=cv2.GaussianBlur(m,(0,0),g)*e
        ff=cv2.GaussianBlur(v.astype(np.float32),(0,0),1)[...,None]*v[...,None];return I*ff+cv2.resize(acc/(w[...,None]+1e-25),I.shape[1::-1])*(1-ff)
    def gray(o): g=cv2.cvtColor(np.clip(o,0,1),6);return np.uint8(np.clip(128+(g-cv2.resize(cv2.GaussianBlur(r8(g),(0,0),12),g.shape[::-1]))*330,0,255))
    blur=lambda I:cv2.resize(cv2.GaussianBlur(r8(I),(0,0),6),I.shape[1::-1]);H=NH;X1=np.arange(FULL,dtype=np.float32)
    def put(s,i):
        z=np.load(f'bk_{s}{i}.npz');x0=int(z['x0']);n=min(z['Q'].shape[1],FULL-x0);v=valid(z['Q'][:,:n].astype(np.float32));A=np.zeros((H,FULL,3),np.float32);V=np.zeros((H,FULL),np.uint8);A[:,x0:x0+n]=fill(z['o'][:,:n].astype(np.float32)/16320,v);V[:,x0:x0+n]=v;return A,V,x0
    for s in LADOS:
        A,VA,_=put(s,0)
        for i,(o0,o1) in enumerate([(int(a*PM),int(b*PM)) for a,b in CFG['muros'][s].get('costuras',[])],1):
            B,VB,xb=put(s,i);c0,c1=max(o0-200,xb),min(FULL,o1+200);b8=r8(((VA[:,c0:c1]>0)&(VB[:,c0:c1]>0)).astype(np.float32))>.95;l=lambda I:np.log(np.maximum(cv2.GaussianBlur(r8(I[:,c0:c1]),(0,0),3),.02));d=l(B)-l(A);g0=np.median(d[b8],0) if b8.any() else np.zeros(3)
            row=np.clip(cv2.GaussianBlur(np.float32([np.median(d[y][b8[y]],0) if b8[y].sum()>8 else g0 for y in range(len(d))])[:,None],(0,0),sigmaX=.1,sigmaY=14)[:,0],-.9,.9);rw=np.stack([np.interp(np.arange(H),np.arange(len(row))*8+4,row[:,j]) for j in range(3)],1).astype(np.float32)[:,None]
            a0,a1=int(max(0,o0-1.2*PM)),int(min(FULL,o1+1.2*PM));A[:,a0:a1]*=np.exp(.5*rw*ss((X1[a0:a1]-(o0-1.1*PM))/(1.1*PM))[None,:,None]);B[:,a0:a1]*=np.exp(-.5*rw*(1-ss((X1[a0:a1]-o1)/(1.1*PM)))[None,:,None])
            c0,c1=max(0,o0-400),min(FULL,o1+400);a_,b_,va,vb=A[:,c0:c1],B[:,c0:c1],VA[:,c0:c1],VB[:,c0:c1];f=.25;sa,sb=[cv2.resize(gray(q),None,fx=f,fy=f,interpolation=3) for q in (a_,b_)];D=cv2.DISOpticalFlow_create(1);D.setFinestScale(1);D.setPatchSize(16);D.setVariationalRefinementAlpha(40)
            fl=D.calc(sa,sb,None)/f;bk=D.calc(sb,sa,None)/f;yy,xx=np.mgrid[:sa.shape[0],:sa.shape[1]].astype(np.float32);inc=np.linalg.norm(cv2.remap(bk,xx+fl[...,0]*f,yy+fl[...,1]*f,1)+fl,axis=2);w=cv2.GaussianBlur(np.minimum(cv2.Sobel(sa,5,1,0)**2+cv2.Sobel(sa,5,0,1)**2,4e4),(0,0),4);w[cv2.resize(((va>0)&(vb>0)).astype(np.uint8),sa.shape[::-1],interpolation=0)==0]=0;w[(np.hypot(fl[...,0],fl[...,1])>85)|(inc>10)]=0
            g=lambda z:cv2.GaussianBlur(z,(0,0),20);sm=np.dstack([g(fl[...,k]*w)/(g(w)+30) for k in (0,1)]);print('costura',s,i,'ganancia',g0.round(2),'coherente',(w>0).mean().round(2),'desfase p95 px',np.percentile(np.abs(sm),95).round(1),flush=True)
            fl=cv2.resize(sm,(c1-c0,H));X=np.arange(c1-c0,dtype=np.float32)[None].repeat(H,0);Y=np.arange(H,dtype=np.float32)[:,None].repeat(c1-c0,1);t=ss((X+c0-o0)/(o1-o0));Aw=cv2.remap(a_,X-fl[...,0]*t,Y-fl[...,1]*t,1,borderMode=1);Bw=cv2.remap(b_,X+fl[...,0]*(1-t),Y+fl[...,1]*(1-t),1,borderMode=1)
            def fe(m,wd): da,db=[np.minimum(cv2.distanceTransform(q,2,3)/wd,1) for q in (va,vb)];wa=(1-m)*da+1e-6*(va>0);wb=m*db+1e-6*(vb>0);return np.where((va==0)&(vb==0),m,wb/(wa+wb+1e-12)).astype(np.float32)[...,None]
            m=fe(ss((X+c0-(o0+o1)/2)/140+.5),90);ml=fe(t,260);la,lb=blur(Aw),blur(Bw);A[:,c0:c1]=la*(1-ml)+lb*ml+(Aw-la)*(1-m)+(Bw-lb)*m;A[:,c1:]=B[:,c1:];VA[:,c0:c1]=va|vb;VA[:,c1:]=VB[:,c1:]
        np.save(f'mg_{s}.npy',np.clip(A*16320,0,65535).astype(np.uint16));np.save(f'mq_{s}.npy',VA)
def limpiar():
    rng=np.random.default_rng(3);tgt=np.float32(CFG.get('color_pared_bgr',[153,160,163]))/255;neu=CFG.get('neutralizar',.7)
    def noise(h,w):
        n=np.zeros((h,w),np.float32)
        for sc,a in ((256,.5),(96,.35),(32,.22),(10,.12),(3,.08),(1,.05)): m=rng.normal(size=(h//sc+4,w//sc+4)).astype(np.float32);n+=a*cv2.resize(m,None,fx=sc,fy=sc,interpolation=2)[:h,:w]
        return n
    for s in LADOS:
        A=np.load(f'mg_{s}.npy').astype(np.float32)/16320;val=np.load(f'mq_{s}.npy').copy();H,W=val.shape;c=CFG['muros'][s];val[:,int(c.get('fin_valido',NM)*PM):]=0;val[:,:6]=0;val=cv2.erode(val,np.ones((25,25)),borderValue=1)
        k=8;h,w=H//k,W//k;v=cv2.resize(val,(w,h),interpolation=0).astype(np.float32);la=np.log(np.maximum(cv2.resize(A,(w,h),interpolation=3),.01));ppm=PPM/k;cx=(np.arange(w)+.5)*k/PM;res=np.zeros_like(la);prof=res.copy();cr=la-la.mean(2,keepdims=True);sat=np.abs(cr-np.median(cr[v>0],0)).max(2)
        secs=[0]+c.get('secciones',[(a+b)/2 for a,b in c.get('costuras',[])])+[NM]
        for it in range(8):   # perfil vertical del hormigon por seccion + residuo suave
            pr=[]
            for x0,x1 in zip(secs,secs[1:]):
                q=(cx>=x0)&(cx<x1);sub=(la-res)[:,q];vv=v[:,q]>0;sq=sat[:,q];row=np.full((h,3),np.nan)
                for y in range(h):
                    ys=slice(max(0,y-1),y+2);ok=vv[ys]&(sq[ys]<.16)
                    if it: ok&=np.abs((sub[ys]-old[len(pr)][y]).mean(2))<.28
                    z=sub[ys][ok]
                    if len(z)>25: row[y]=np.percentile(z,50 if it else 60,axis=0)
                for j in range(3):
                    g=np.isfinite(row[:,j]);row[:,j]=np.interp(np.arange(h),np.nonzero(g)[0],row[g,j]) if g.any() else np.median(la[v>0][:,j]);ha=np.hanning(15)[1:-1];row[:,j]=np.convolve(np.pad(row[:,j],6,'edge'),ha/ha.sum(),'valid')
                pr.append(row)
            old=pr;pa=np.stack(pr);xs=sum([[a+min(.35,(b-a)*.35),b-min(.35,(b-a)*.35)] for a,b in zip(secs,secs[1:])],[])
            for j in range(3):
                for y in range(h): prof[y,:,j]=np.interp(cx,xs,np.repeat(pa[:,y,j],2))
            d_=la-prof;e=d_-res;dl=e.mean(2);m=v*np.exp(-(np.abs(e-dl[...,None]).max(2)/.09)**2)*(np.abs(dl)<(.35 if it<3 else .22))*(sat<.2);a,b=(1.,.4) if it<4 else (.7,.28);g=lambda z:cv2.GaussianBlur(z.astype(np.float32),(0,0),sigmaX=a*ppm,sigmaY=b*ppm,borderType=1);den=g(m)+.06;res=np.clip(np.dstack([g(d_[...,j]*m) for j in range(3)])/den[...,None],-.6,.6)
        est=prof+res;le=est.mean(2,keepdims=True);che=est-le;gc=np.median(che[v>0],0);est=le+che-gc+gc*neu;o=A/np.exp(cv2.resize(cv2.GaussianBlur(est.astype(np.float32),(0,0),2),(W,H)))*tgt;o=np.where(o>.8,.8+.2*(1-np.exp(-(o-.8)/.2)),o);tt=np.float32(tgt*np.exp(gc*(1-neu)))
        if len(pn)>2: rr=np.float32(np.clip((np.arange(H)-Hpx[-2]-11)/50,0,1)*.85)[:,None,None];o=o*(1-rr)+(o/tt).mean(2,keepdims=True)*tt*rr   # chaflan: casi sin color, solo ruido de sensor
        vf=cv2.GaussianBlur(cv2.erode(val,np.ones((61,61)),borderValue=1).astype(np.float32),(0,0),16)[...,None];o=np.clip(o*vf+tt*(1+.05*noise(H,W)[...,None])*(1-vf),0,1)
        for x0,x1 in c.get('quitar_tinte',[]):   # manchas azul/verde en hormigon mal iluminado
            X0,X1=int(x0*PM),int(x1*PM);z=o[:,X0:X1];zz=np.log(np.maximum(r8(z),.02));t0=np.log(tt);e=zz-zz.mean(2,keepdims=True)-(t0-t0.mean());m=((np.abs(e).max(2)<.42)&(e[...,1]-np.maximum(e[...,0],e[...,2])<.12)&(np.abs(zz.mean(2)-t0.mean())<.9)).astype(np.float32);g=lambda q:cv2.GaussianBlur(np.float32(q),(0,0),9);cor=cv2.resize(np.dstack([g(e[...,j]*m) for j in range(3)])/(g(m)+.02)[...,None],(X1-X0,H));n=X1-X0;r=np.float32(np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/250,0,1))[None,:,None];o[:,X0:X1]=z*np.exp(-cor*r)
        o=np.uint8(np.clip(o+.45*(o-cv2.GaussianBlur(o,(0,0),2.2)),0,1)*255);np.save(f'alb_{s}.npy',o);d=(o if s=='L' else o[:,::-1])[::-1];cv2.imwrite(f's/muro_{s}.jpg',np.vstack(np.split(cv2.resize(d,(8192,int(NH*8192/FULL)),interpolation=3),4,axis=1)))
    print('mira s/muro_L.jpg y s/muro_R.jpg')
def exportar():
    med=[]
    for s in LADOS:
        a=np.load(f'alb_{s}.npy')[::-1];a=a if s=='L' else a[:,::-1];med.append(np.median(a.reshape(-1,3)[::50],0))
        for i in (0,1): cv2.imwrite(f'out/tex/muro_{"izq" if s=="L" else "dcho"}_{i+1}.jpg',a[:,i*(FULL//2):(i+1)*(FULL//2)],[1,95])
    base=np.mean(med,0)/255;u=ESC;cam={};al=[(s,k,pi) for s in LADOS for k,pi in tramos(s)];n_={m['k']:m['n'] for m in SF['modelos']}
    de=CFG.get('decal_portal')
    if de:   # algo pintado en la cara exterior de la boca
        k,pi=next((k,pi) for k,pi in tramos('R') if k==de['k']);m=Mod('R',k,pi);z0,bs,bd,bh=m.basis();q=360;f,R,t=min(m.cs,key=lambda c:abs(c[0]-de['fotograma']));l0,l1=de['lat'];h0,h1=de['alto'];x,y,z=proj(R,t,z0,bd,bh,np.arange(l0,l1,1/q),np.arange(h1,h0,-1/q));p=np.maximum(cv2.remap(lin(f),np.nan_to_num(x).astype(np.float32),np.nan_to_num(y).astype(np.float32),2)[:,::-1].astype(np.float32)/255,.004)
        g=cv2.dilate(r8(cv2.GaussianBlur(p,(0,0),1)),np.ones((9,9)));g=cv2.resize(cv2.GaussianBlur(g,(0,0),6),p.shape[1::-1]);cv2.imwrite('out/tex/decal_portal.jpg',cv2.resize(np.uint8(np.clip(p/g*base*1.05,0,1)*255),None,fx=2,fy=2,interpolation=2),[1,95])
    for s,k,pi in sorted(al,key=lambda t:-n_.get(t[1],len(cams(t[1])[1]))):
        m=Mod(s,k,pi);z0,bs,bd,bh=m.basis();B=np.stack([(-bd if s=='R' else bd)/u,bs/u,bh/u],1);org=z0+bh*ZS+bd*(WU/2);sc=np.cbrt(np.linalg.det(B))
        for f,R,t in m.cs:
            U,_,Vt=np.linalg.svd((B/sc).T@R.T@np.diag([1,-1,-1.]));cam.setdefault(f,(np.linalg.solve(B,-R.T@t-org).tolist(),(U@Vt).tolist()))
    fr=sorted(cam);P=np.array([cam[f][0] for f in fr]);v=np.linalg.norm(np.diff(P,axis=0),axis=1)/np.diff(fr);sal=[(fr[i],fr[i+1]) for i in np.nonzero(v*SF['fps']>4)[0]];print('camara:',len(fr),'posiciones; saltos a revisar',sal[:8]);json.dump(dict(cam={str(f):cam[f] for f in fr},base=base.tolist()),open('cam.json','w'))
for f in fases: globals()[f]()

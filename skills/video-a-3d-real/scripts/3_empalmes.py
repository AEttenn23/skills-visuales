#!/usr/bin/env python3
"""Une tramos vecinos (similitud 2D). Automatico por SIFT; si un par sale MAL, deja s/emp_A.jpg|s/emp_B.jpg (B y A a 150 px por distancia)
para leer 3-5 puntos comunes a ojo y ponerlos en proyecto.json -> "semillas": {"5_0>3_0":{"a":[[x,y]..],"b":[[x,y]..]}}"""
from comun import *
sf=cv2.SIFT_create(20000,contrastThreshold=.008);cl=cv2.createCLAHE(3,(8,8)); SS=150
def ancho(k,pi,lado):
    X,Y,n,O,d=plano(k,pi);e=extent(k,pi); u0=(e[0,0] if lado<0 else e[1,0])-3*d; st=d/SS; u=np.arange(u0,u0+6*d,st);v=np.arange(e[1,1]+.9*d,e[0,1]-.9*d,-st)
    b=np.zeros((len(v),len(u)),np.float32);o=np.zeros((len(v),len(u),3),np.uint8);frontal(k,pi,u,v,O,X,Y,b,o,esc=1); o=aclara(o,.5)
    return o,np.array([[st,0,u0],[0,-st,v[0]],[0,0,1]])
def feats(o): 
    g=cv2.GaussianBlur(cl.apply(cv2.cvtColor(o,6)),(0,0),1);mk=cv2.erode((o.sum(2)>0).astype(np.uint8)*255,np.ones((9,9)));k,d=sf.detectAndCompute(g,mk);return np.float32([x.pt for x in k]),d/np.linalg.norm(d,axis=1,keepdims=1)
res={}
for s in LADOS:
    t=tramos(s)
    for a,b in zip(t,t[1:]):   # el tramo siguiente entra por la derecha en L y por la izquierda en R
        oa,Ma=ancho(*a,SG[s]);ob,Mb=ancho(*b,-SG[s]); pa,da=feats(oa);pb,db=feats(ob); key=f'{a[0]}_{a[1]}>{b[0]}_{b[1]}'; se=CFG.get('semillas',{}).get(key); T=None;n=0
        if se:
            A,B=np.float32(se['a']),np.float32(se['b']);T,_=cv2.estimateAffinePartial2D(B,A,method=cv2.LMEDS); sel=(B,A)
            for rad in (12,6,4):
                w=pb@T[:,:2].T+T[:,2];D=np.linalg.norm(w[:,None]-pa[None],axis=2)<rad;ds=np.where(D,2-2*db@da.T,9);j=ds.argmin(1);ok=(ds[np.arange(len(j)),j]<.55)&(ds.argmin(0)[j]==np.arange(len(j)))
                if ok.sum()<12: break
                T2,i=cv2.estimateAffinePartial2D(pb[ok],pa[j[ok]],ransacReprojThreshold=2.5,maxIters=9999);i=i.ravel()>0
                if i.sum()<12: break
                T=T2;n=int(i.sum());sel=(pb[ok][i],pa[j[ok]][i])
            estado=f'semillas, error {np.linalg.norm(B@T[:,:2].T+T[:,2]-A,axis=1).max():.1f}px'
        else:
            m=[x for x,y in cv2.BFMatcher().knnMatch(db,da,k=2) if x.distance<.78*y.distance]; estado='MAL'
            if len(m)>8:
                B=np.float32([pb[x.queryIdx] for x in m]);A=np.float32([pa[x.trainIdx] for x in m]);T,i=cv2.estimateAffinePartial2D(B,A,ransacReprojThreshold=7,maxIters=20000,confidence=.9999)
                if T is not None: i=i.ravel()>0;n=int(i.sum());rot=np.degrees(np.arctan2(T[1,0],T[0,0]));sel=(B[i],A[i]); estado='ok' if n>=14 and abs(rot)<18 else 'MAL'
        cv2.imwrite('s/emp_A.jpg' if estado!='MAL' else f's/emp_{key.replace(">","-")}_A.jpg',oa); cv2.imwrite('s/emp_B.jpg' if estado!='MAL' else f's/emp_{key.replace(">","-")}_B.jpg',ob)
        print(s,key,estado,'coincidencias',n,'escala',np.hypot(*T[0,:2]).round(3) if T is not None else '-','giro',np.degrees(np.arctan2(T[1,0],T[0,0])).round(1) if T is not None else '-')
        if T is None: continue
        w=cv2.warpAffine(ob,T,oa.shape[1::-1]);q=np.dstack([cv2.cvtColor(w,6)]*2+[cv2.cvtColor(oa,6)]);cv2.imwrite(f's/sup_{key.replace(">","-")}.jpg',q)
        L=lambda M,p:(np.c_[p,np.ones(len(p))]@M.T)[:,:2]; r=np.random.default_rng(0).permutation(len(sel[0]))[:40]
        res[(a,b)]=dict(M=Ma@np.vstack([T,[0,0,1]])@np.linalg.inv(Mb),pa=L(Ma,sel[1][r]),pb=L(Mb,sel[0][r]))
pickle.dump(res,open('empalmes.pkl','wb'))
import glob; g=sorted(glob.glob('s/sup_*.jpg'))
if g: hoja('s/empalmes.jpg',[(x[6:-4],x) for x in g],3,640)
print('mira s/empalmes.jpg: rojo=A, cian=B; si encajan, los trazos salen grises')

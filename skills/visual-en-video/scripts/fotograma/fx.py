import cv2,numpy as np
W,H=1080,1920;G=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s)
z=dict(np.load('fr/lay_b.npz'));I=z['I'].astype(np.float32);mask=np.clip(z['E']/.3,0,1)[...,None];y,x=np.mgrid[0:H,0:W].astype(np.float32)
# estela: poses anteriores que se quedan un instante en los LED, rotas en filas
acc=np.zeros_like(I)
for k,(p,w,s) in enumerate(((31,.62,1.5),(26,.40,2.6),(21,.24,4.))):
    e=cv2.imread(f'bb/echo_{p}.png',-1).astype(np.float32)/65535;e=cv2.resize(e,(W,H),interpolation=cv2.INTER_LINEAR);c,al=e[...,:3],e[...,3:]
    lum=c@np.array([.2,.4,.4],np.float32);c=c*.45+lum[...,None]*np.array([.10,.09,1.25],np.float32)
    edge=np.clip(al[...,0]-G(al[...,0],14),0,1)[...,None]*np.array([.10,.08,.9],np.float32)
    row=(np.sin(y*2*np.pi/7.)>-.25).astype(np.float32);rnd=np.random.default_rng(p).random(H//14+1).repeat(14)[:H];gap=(rnd>.12+.14*k).astype(np.float32)[:,None]
    sh=((rnd>.86)*np.random.default_rng(p+1).integers(8,34)).astype(np.float32)[:,None];t=(c*1.5+edge*1.2)*al*(row*gap)[...,None]
    t=cv2.remap(t,(x+sh).astype(np.float32),y,cv2.INTER_LINEAR);acc=np.maximum(acc,G(t,s*.6)*w)
z['I']=(I+acc*(1-mask)*1.5).astype(np.float32);np.savez('fr/lay_e.npz',**z)

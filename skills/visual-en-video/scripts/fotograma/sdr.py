import numpy as np,cv2
W,H=1080,1920
def sdr(E,expo=1.0,sat=1.0):
    a,b,c=.17883277,.28466892,.55991073
    L=np.where(E<=.5,E*E/3,(np.exp((E-c)/a)+b)/12)
    Y=L@np.array([.2627,.6780,.0593]);L=L*np.power(np.maximum(Y,1e-6),.2)[...,None]          # OOTF, 1.0 = 1000 nits
    L=L*1000/203*expo                                                                          # blanco difuso = 1
    M=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]]);R=L@M.T
    Y=np.maximum(R@np.array([.2126,.7152,.0722]),1e-6)[...,None]
    # curva sobre la luminancia, con hombro suave
    k=.55;Yt=np.where(Y<k,Y,k+(1-k)*(1-np.exp(-(Y-k)/(1-k)*.75)));R=R*Yt/Y
    # compresion de gama hacia el gris de igual luminancia: no recorta canales, conserva tono
    d=(R-Yt)*sat;mx=np.maximum(d.max(-1,keepdims=True)/np.maximum(1-Yt,1e-4),(-d).max(-1,keepdims=True)/np.maximum(Yt,1e-4))
    t=.72;g=np.where(mx>t,(t+(1-t)*np.tanh((mx-t)/(1-t)/1.6))/np.maximum(mx,1e-6),1);R=Yt+d*g
    return np.power(np.clip(R,0,1),1/2.2)
if __name__=='__main__':
    raw=np.fromfile('fr/hlg.raw',np.uint16).reshape(-1,H,W,3)
    f=raw[15].astype(np.float64)/65535;old=cv2.imread('fr/full_16.png')
    o=[cv2.resize(old,(540,960),interpolation=3)]
    for e in(.75,1.0,1.4):o.append(cv2.resize((sdr(f[::2,::2],e)[...,::-1]*255).astype(np.uint8),(540,960)))
    cv2.imwrite('prev/c.jpg',np.hstack(o))

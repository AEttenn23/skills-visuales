# deja la boca de la tienda en el plano e=E0, aplomada, y guarda como pasar de las coordenadas viejas a las nuevas
import numpy as np
z=np.load('vid/pose11.npz');nl=list(z['nl']);L={n:z['L'][nl.index(n)] for n in nl};QW,pw=z['QW'],z['pw']
pm=L['P'].mean(0);jm=L['J'].mean(0);a=np.arctan2(jm[2]-pm[2],jm[0]-pm[0]);c,s=np.cos(a),np.sin(a);Q2=np.array([[c,0,s],[0,1,0],[-s,0,c]]);p2=np.array([pm[0],0,pm[2]]);E0=1.53;sh=np.array([0,0,-E0-pm[2]])
f2=lambda X:(X-p2)@Q2.T+p2+sh
R=z['R'];C=np.array([-r.T@t for r,t in zip(R,z['t'])]);Rn=R@Q2.T;Cn=f2(C);tn=np.array([-r@q for r,q in zip(Rn,Cn)]);Ln={n:f2(L[n]) for n in nl}
M=Q2@QW;b=f2((np.zeros(3)-pw)@QW.T+pw)          # Xn = M Xo + b   (u,v,-e)
np.savez('vid/pose12.npz',f=z['f'],R=Rn,t=tn,M=M,b=b,E0=E0,**{'L'+n:Ln[n]*[1,1,-1] for n in nl})
print('giro',np.degrees(a).round(2),{n:(Ln[n]*[1,1,-1]).round(3).tolist() for n in 'PJS'});A=np.array([1,1,-1.])
for t in(30,48,60,75,90,100):
    V=np.load(f'vid/b5/p{t:03d}.npy');W=(V*A)@M.T+b;W=W*A;print(t,'viejo',V.min(0).round(2),V.max(0).round(2),'nuevo',W.min(0).round(2),W.max(0).round(2))
print('KC',((np.array([1.62,.9,.42])*A)@M.T+b)*A,'C',(Cn[::10]*A).round(2).tolist())

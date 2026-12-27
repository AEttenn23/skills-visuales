# une: inicio corregido (pose8) + centro (pose2) + final (sfm hasta 90, luego canto+cartel)
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import brentq,minimize_scalar
from scipy.ndimage import gaussian_filter1d as g1
A=np.array([1,1,-1.]);a=np.load('vid/pose8.npz');b=np.load('vid/fin_pose.npz');Fa={int(f):i for i,f in enumerate(a['f'])};Fb={int(f):i for i,f in enumerate(b['f'])};H=np.load('vid/hueco.npy',allow_pickle=True).item()
R={t:a['R'][Fa[t]] for t in range(20,80)};T={t:a['t'][Fa[t]] for t in range(20,80)}
for t in range(80,91):R[t]=b['R'][Fb[t]];T[t]=b['t'][Fb[t]]
C={t:-R[t].T@T[t] for t in R}
def rayo(t,x,y):d=R[t].T@np.array([(x-540)/1500,(y-960)/1500,1.]);return d
us=[]
for t in range(85,91):
    (ja,jb),(sa,sb),_=H[t];r=[]
    for y in(400,800,1200):
        d=rayo(t,ja+jb*y,y);s=(-1.38-C[t][2])/d[2];r.append((C[t]+s*d)[:2].round(2).tolist())
    yq=(sa+sb*ja)/(1-sb*jb);d=rayo(t,ja+jb*yq,yq);s=(-1.38-C[t][2])/d[2];r.append(('esq',(C[t]+s*d)[:2].round(2).tolist()));us.append(r);print(t,r)
np.save('vid/_us.npy',np.array([[q[0] for q in r[:3]] for r in us]))
U1=3.21;DR_=None;v_c=(C[90]-C[82])/8;r0=Ro.from_matrix(R[90])
for t in range(90,113):
    (ja,jb),(sa,sb),_=H[t];C[t]=C[90]+v_c*(t-90)*[1,.3,1];Rb=R[90] if t==90 else None;yq=(sa+sb*ja)/(1-sb*jb);q0=np.array([ja+jb*yq,yq]);y1=yq+450;q1=np.array([ja+jb*y1,y1]);w=lambda q:np.array([(q[0]-540)/1500,(q[1]-960)/1500,1.])/np.linalg.norm([(q[0]-540)/1500,(q[1]-960)/1500,1.]);d0,d1=w(q0),w(q1);an=np.arccos(d0@d1);P0=np.array([U1,0,-1.38]);u=lambda v:(np.array([U1,v,-1.38])-C[t])/np.linalg.norm(np.array([U1,v,-1.38])-C[t])
    v2=minimize_scalar(lambda v:(np.arccos(np.clip(u(0)@u(v),-1,1))-an)**2,bounds=(.02,2.5),method='bounded').x;Q,_=Ro.align_vectors([d0,d1],[u(0),u(v2)]);DR_=(Ro.from_matrix(Rb)*Q.inv()) if t==90 else DR_;R[t]=(DR_*Q).as_matrix();T[t]=-R[t]@C[t]
for t in range(113,120):C[t]=C[112]+v_c*(t-112);R[t]=R[112];T[t]=-R[t]@C[t]
print('salto 90-91 grados',np.degrees(np.linalg.norm((Ro.from_matrix(R[91])*Ro.from_matrix(R[90]).inv()).as_rotvec())).round(2),'otros',[np.degrees(np.linalg.norm((Ro.from_matrix(R[t+1])*Ro.from_matrix(R[t]).inv()).as_rotvec())).round(1) for t in range(84,112)])
k=sorted(R);np.savez('vid/pose9.npz',f=k,R=np.array([R[t] for t in k]),t=np.array([T[t] for t in k]))
for t in range(80,113,2):
    p=[(R[t]@(np.array(q)*A)+T[t]) for q in((1.62,.9,.42),(1.3,.9,.8),(2.1,.9,.4))];print(t,[(p_[:2]/p_[2]*1500+[540,960]).round().astype(int).tolist() if p_[2]>.1 else None for p_ in p],end=' ')

s=open('/home/claude/vid/dens.py').read();exec(s.split("for it in range(4):")[0])
from scipy.spatial.transform import Rotation as Ro
Z6=np.load('vid/pose6.npz');RR=np.array(Z6['R']);TT=np.array(Z6['t']);Ci={t:-RR[F[t]].T@TT[F[t]] for t in F}
K=lambda t,x,y:(rect_map(t,x,y))
def rect_map(t,x,y):      # pixel real de una marca puesta en la imagen enderezada
    P=np.array([U[0]+x/S,V[0]+y/S,-1.38]);p=RR[F[t]]@P+TT[F[t]];return p[:2]/p[2]*1500+[540,960]
def gira(t,px,P,C,w=None):
    a=np.c_[(np.array(px)-[540,960])/1500,np.ones(len(px))];a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.array(P)-C;b/=np.linalg.norm(b,axis=1,keepdims=True);Q,_=Ro.align_vectors(a,b,weights=w);R=Q.as_matrix();RR[F[t]]=R;TT[F[t]]=-R@C
    p=(np.array(P)-C)@R.T;return np.linalg.norm(p[:,:2]/p[:,2:]*1500+[540,960]-np.array(px),axis=1)
M={37:((678,410),(660,290)),38:((677,372),(663,210)),39:((677,370),(662,210)),40:((699,372),(699,200)),41:((699,368),(696,240)),42:((702,370),(701,250)),43:((704,355),(708,280))}
for t,(d,a) in M.items():
    px=[rect_map(t,*d),rect_map(t,*a)];n=float(np.hypot(d[0]-a[0],d[1]-a[1]));P=[[U[0]+699/S,V[0]+371/S,-1.38],[U[0]+699/S,V[0]+(371-n)/S,-1.38]];R0=RR[F[t]].copy();e=gira(t,px,P,Ci[t]);print(t,'giro px',(((Ro.from_matrix(RR[F[t]])*Ro.from_matrix(R0).inv()).as_rotvec())*1500).round().tolist(),'res',e.round(1).tolist())
D_=np.array([13/S,-95/S,0])
for t in range(20,37):C=Ci[t]+D_;TT[F[t]]=-RR[F[t]]@C
# 43-46: puntos reales del interior triangulados con las camaras buenas de 47-54
o=np.load('vid/obs2.npy');Zp=np.load('vid/pose2.npz');Fp={int(q):i for i,q in enumerate(Zp['f'])};by={}
for a in o:by.setdefault(int(a[1]),{})[int(a[0])]=a[2:]
def tri(ob):
    A_=[];
    for t,p in ob:
        R,T=Zp['R'][Fp[t]],Zp['t'][Fp[t]];M_=np.c_[R,T[:,None]];x,y=(p[0]-540)/1500,(p[1]-960)/1500;A_+=[x*M_[2]-M_[0],y*M_[2]-M_[1]]
    v=np.linalg.svd(np.array(A_))[2][-1];return v[:3]/v[3]
DEL={43:(Ro.from_matrix(RR[F[43]])*Ro.from_matrix(np.array(Z6['R'])[F[43]]).inv()).as_rotvec()}
for t in(46,45,44):
    px=[];P=[]
    for k,d in by.items():
        g=[(q,d[q]) for q in d if 46<=q<=58 and q!=t]
        if t in d and len(g)>=2:
            X=tri(g);e=[]
            for q,p in g:c=Zp['R'][Fp[q]]@X+Zp['t'][Fp[q]];e.append(np.linalg.norm(c[:2]/c[2]*1500+[540,960]-p) if c[2]>.2 else 99)
            if max(e)<5:px.append(d[t]);P.append(X)
    if len(px)<8:print(t,'pocos',len(px));continue
    px=np.array(px);P=np.array(P);k=np.ones(len(px),bool);R0=RR[F[t]].copy()
    for _ in range(4):e=np.full(len(px),0.);e[k]=gira(t,px[k],P[k],Ci[t]);c=(P-Ci[t])@RR[F[t]].T;e=np.linalg.norm(c[:,:2]/c[:,2:]*1500+[540,960]-px,axis=1);k=e<max(8,1.5*np.median(e))
    print(t,'pts',len(px),'res',np.median(e).round(1),'giro px',(((Ro.from_matrix(RR[F[t]])*Ro.from_matrix(R0).inv()).as_rotvec())*1500).round().tolist())
B={q:np.array(Z6['R'])[F[q]] for q in(43,44,45,46,47)};d_=lambda q:(Ro.from_matrix(RR[F[q]])*Ro.from_matrix(B[q]).inv()).as_rotvec()
for t in(44,45):
    if np.linalg.norm(d_(t))<1e-9:
        b=next(q for q in(45,46,47) if q>t and (np.linalg.norm(d_(q))>1e-9 or q==47));w=(t-43)/(b-43);R=(Ro.from_rotvec(d_(43)*(1-w)+d_(b)*w)*Ro.from_matrix(B[t])).as_matrix();RR[F[t]]=R;TT[F[t]]=-R@Ci[t]
print('correccion final px',{t:(d_(t)*1500).round().tolist() for t in B})
np.savez('vid/pose8.npz',f=f,R=RR,t=TT,U0=.328);q=[]
for t in range(28,46):
    IM.setdefault(t,None)
    if IM[t] is None:continue
    r_,m,_,_=rect(RR[F[t]],TT[F[t]],t);r_=cv2.resize((r_*m).astype(np.uint8),(300,284),interpolation=cv2.INTER_AREA);cv2.putText(r_,str(t),(4,18),0,.5,255,1);cv2.line(r_,(236,0),(236,284),200,1);cv2.line(r_,(0,125),(300,125),200,1);q.append(r_)
cv2.imwrite('vid/test/r.jpg',np.vstack([np.hstack(q[:8]),np.hstack(q[8:16])]))

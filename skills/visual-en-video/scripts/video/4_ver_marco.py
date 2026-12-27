import sys;sys.path.insert(0,'/home/claude/bb')
from geo import *
z=np.load(sys.argv[1]);F=dict(zip(z['f'].tolist(),range(len(z['f']))));K2=K.copy();K2[:2]/=2
E0,UL,UR,VT=[float(q) for q in sys.argv[2:6]]
def poly(Rt,P):
    R,t=Rt;P=np.array(P,float);S=[]
    for a,b in zip(P,np.roll(P,-1,0)):
        for s in np.linspace(0,1,40,endpoint=False):S.append(a+(b-a)*s)
    c=(np.array(S)*[1,1,-1])@R.T+t;return c
T=[]
for f in [int(q) for q in sys.argv[7].split(',')]:
    i=cv2.imread(f'fr/{f+1:03d}.jpg');Rt=(z['R'][F[f]],z['t'][F[f]])
    for P,col in(([(UL,VT,E0),(UR,VT,E0),(UR,2.7,E0),(UL,2.7,E0)],(0,255,0)),([(0,0,0),(UR,0,0),(UR,2.7,0),(0,2.7,0)],(255,255,0)),([(0,0,0),(0,0,E0),(0,2.7,E0),(0,2.7,0)],(255,0,255))):
        c=poly(Rt,P)
        for p,q in zip(c,np.roll(c,-1,0)):
            if p[2]>.1 and q[2]>.1:
                p2,q2=[(K2@w)[:2]/w[2] for w in(p,q)]
                if max(map(abs,(*p2,*q2)))<5000:cv2.line(i,tuple(int(v) for v in p2),tuple(int(v) for v in q2),col,2)
    cv2.putText(i,str(f),(8,30),0,.9,(0,255,255),2);T.append(cv2.resize(i,(300,533)))
while len(T)%8:T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[6],np.vstack([np.hstack(T[k:k+8]) for k in range(0,len(T),8)]))

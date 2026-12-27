import cv2,numpy as np
f,cx,cy=1500.,540.,960.
Q=np.float32([[300,655],[1150,92],[1540,2041],[535,1709]])
h=cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]),Q)
K=np.array([[f,0,cx],[0,f,cy],[0,0,1]]);B=np.linalg.inv(K)@h;B*=2.7/np.linalg.norm(B[:,1])
WW=np.linalg.norm(B[:,0]);u_,v_=B[:,0]/WW,B[:,1]/2.7
u_=u_-v_*(u_@v_);u_/=np.linalg.norm(u_)          # base ortonormal
n=np.cross(u_,v_);n=-n if n@B[:,2]>0 else n;O=B[:,2]
def place(V,yaw,s,u,vb,e):
    # yaw: hacia donde apunta -X del personaje: 0 = fuera de la pared, + = hacia la izquierda
    a=np.radians(yaw);out=np.cos(a)*n-np.sin(a)*u_;side=np.cos(a)*u_+np.sin(a)*n
    c=np.array([0.,0,0]);W=(V-c)*s
    # (-x)->out ; z->-v ; mano derecha: y = z x x
    z=-v_;x=-out;y=np.cross(z,x)
    return O+u*u_+vb*v_+e*n+W[:,:1]*x+W[:,1:2]*y+W[:,2:]*z

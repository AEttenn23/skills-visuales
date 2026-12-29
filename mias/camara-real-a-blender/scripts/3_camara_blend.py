#!/usr/bin/env python3
"""Dentro de la carpeta (tras 1_sfm.py y 2_planos.py): camara real + nube de puntos + planos que reciben sombra -> out/NOMBRE.blend y out/fondo_NOMBRE.mp4
uso: 3_camara_blend.py NOMBRE [--modelo K] [--altura_movil 1.5 | --escala M_POR_UNIDAD] [--comprobar]
--altura_movil: metros del movil al suelo; fija la escala. --comprobar: saca s/encaje.jpg (rejilla 3D sobre el video)"""
import argparse,math,subprocess
a=argparse.ArgumentParser();a.add_argument('nombre');a.add_argument('--modelo',type=int);a.add_argument('--altura_movil',type=float,default=1.5);a.add_argument('--escala',type=float);a.add_argument('--comprobar',action='store_true');a=a.parse_args()
from comun import *
import bpy
from mathutils import Matrix
k=a.modelo if a.modelo is not None else max((m for m in SF['modelos'] if str(m['k']) in PL),key=lambda m:m['n'])['k'];P,cs=cams(k);C=np.array([-R.T@t for f,R,t in cs]);pls=PL[str(k)]['planes'];up=np.array(PL[str(k)]['up'])
par=[np.array(p['n']) for p in pls if p['tipo']=='pared' and p['inl']>.05*len(P)];su=[p for p in pls if p['tipo']!='pared' and np.array(p['n'])@up>.8 and p['inl']>.03*len(P)]
if su: Z=np.array(su[0]['n']);z0=float(np.array(su[0]['c'])@Z);src='plano del suelo'
else:   # sin suelo: vertical perpendicular a las paredes; suelo = puntos mas bajos
    Z=up.copy()
    for q in par: Z-=q*(Z@q)
    Z/=np.linalg.norm(Z);z0=float(np.percentile(P@Z,1));src='estimado con los puntos mas bajos (revisar)'
X=par[0]-Z*(par[0]@Z) if par else np.cross(Z,[0,0,1.]);X/=np.linalg.norm(X);Y=np.cross(Z,X);B=np.stack([X,Y,Z],1);h=float(np.median(C@Z)-z0);e=a.escala or a.altura_movil/h;org=C[0]-Z*(C[0]@Z-z0)
T=lambda p:(p-org)@B*e;print('modelo',k,'| fotogramas',cs[0][0],'-',cs[-1][0],'| suelo:',src,'| escala',round(e,4))
os.makedirs('out',exist_ok=True);f0,f1=cs[0][0],cs[-1][0];mp4=f'out/fondo_{a.nombre}.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(SF['fps']),'-start_number',str(f0),'-i','all/%04d.jpg','-frames:v',str(f1-f0+1),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p',mp4],check=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.resolution_x,sc.render.resolution_y=W0,H0;fr=SF['fps'];sc.render.fps=round(fr);sc.render.fps_base=round(fr)/fr;sc.frame_start,sc.frame_end=f0,f1;sc.render.film_transparent=True;sc.render.engine='CYCLES'
def col(n): c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
cC,cP,cS,cO=[col(n) for n in ('CAMARA','PUNTOS_ref','RECEPTORES_sombra','TU_3D_AQUI')]
c=bpy.data.cameras.new('Cam_real');c.sensor_fit='VERTICAL' if H0>=W0 else 'HORIZONTAL';M=max(W0,H0);c.sensor_width=c.sensor_height=24;c.lens=F/M*24;c.clip_start=.02;ob=bpy.data.objects.new('Cam_real',c);cC.objects.link(ob);ob.rotation_mode='QUATERNION';prev=None
for f,R,t in cs:
    q=Matrix((B.T@R.T@np.diag([1,-1,-1.])).tolist()).to_quaternion()
    if prev and prev.dot(q)<0: q.negate()
    prev=q.copy();ob.location=T(-R.T@t);ob.rotation_quaternion=q;ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_quaternion',frame=f)
im=bpy.data.images.new('fondo',8,8);im.source='MOVIE';im.filepath=f'//fondo_{a.nombre}.mp4';bg=c.background_images.new();bg.image=im;bg.alpha=1;c.show_background_images=True;iu=bg.image_user;iu.frame_start=f0;iu.frame_duration=f1-f0+1;iu.use_auto_refresh=True
me=bpy.data.meshes.new('Puntos');me.from_pydata(T(P).tolist(),[],[]);o=bpy.data.objects.new('Puntos',me);cP.objects.link(o);o.hide_render=True
def plano_(n,cen,ax,ay,hx,hy):
    me=bpy.data.meshes.new(n);me.from_pydata([(cen+ax*i*hx+ay*j*hy).tolist() for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)]);o=bpy.data.objects.new(n,me);cS.objects.link(o);o.is_shadow_catcher=True;o.display_type='WIRE'
Pt=T(P);m=(np.percentile(Pt,2,0)+np.percentile(Pt,98,0))/2;r=(np.percentile(Pt,98,0)-np.percentile(Pt,2,0))/2+1;plano_('Suelo',np.array([m[0],m[1],0]),np.array([1.,0,0]),np.array([0,1.,0]),*r[:2])
for i,p in enumerate([p for p in pls if p['tipo']=='pared' and p['inl']>.05*len(P)]):
    n=B.T@np.array(p['n']);hv=np.cross([0,0,1.],n);hv/=np.linalg.norm(hv);cp=T(np.array(p['c']));q=Pt[np.abs((Pt-cp)@n)<.03*p['d']*e];a0,a1=np.percentile((q-cp)@hv,[1,99]);zt=np.percentile(q[:,2],99);cen=cp+hv*(a0+a1)/2;cen[2]=zt/2;plano_(f'Pared_{i+1}',cen,hv,np.array([0,0,1.]),(a1-a0)/2+.3,zt/2+.2)
sc.camera=ob;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'out/{a.nombre}.blend'),compress=True)
r2=((W0/2/F)**2+(H0/2/F)**2);er=abs(K1)*r2*math.hypot(W0/2,H0/2);print(f'distorsion de lente no modelada: hasta {er:.0f} px en las esquinas'+(' (desdistorsiona el render si el 3D toca el borde)' if er>4 else ''))
v=[b[0]-a_[0] for a_,b in zip(cs,cs[1:])];print('fotogramas sin camara propia (interpolados):',sum(x-1 for x in v),'| mayor hueco',max(v))
if a.comprobar:   # reproyecta los puntos y una rejilla de 0,5 m en suelo/paredes con la camara de Blender
    from bpy_extras.object_utils import world_to_camera_view as wv
    from mathutils import Vector
    ims=[]
    for f,R,t in cs[::max(1,len(cs)//5)][:5]:
        sc.frame_set(f);I=aclara(lin(f),.7);err=[]
        for p in P[::max(1,len(P)//400)]:
            s=R@p+t
            if s[2]<=0: continue
            x,y=F*s[0]/s[2]+CX,F*s[1]/s[2]+CY;w=wv(sc,ob,Vector(T(p)));bx,by=w.x*W0,(1-w.y)*H0
            if 0<x<W0 and 0<y<H0: err.append(np.hypot(bx-x,by-y));cv2.circle(I,(int(bx),int(by)),5,(0,255,255),-1)
        for o in cS.objects:
            vs=[o.matrix_world@v.co for v in o.data.vertices];nu,nv=[max(1,round((vs[i]-vs[0]).length/.5)) for i in (1,3)]
            for i in range(nu+1):
                for j in range(nv+1):
                    for di,dj in ((1,0),(0,1)):
                        if i+di>nu or j+dj>nv: continue
                        g=[wv(sc,ob,vs[0]+(vs[1]-vs[0])*(ii/nu)+(vs[3]-vs[0])*(jj/nv)) for ii,jj in ((i,j),(i+di,j+dj))]
                        if min(g[0].z,g[1].z)>.1 and max(abs(q.x)+abs(q.y) for q in g)<8: cv2.line(I,*[(int(q.x*W0),int((1-q.y)*H0)) for q in g],(80,255,80) if o.name=='Suelo' else (255,160,60),2)
        ims.append((f'f{f} error {np.median(err):.2f}px',I))
    hoja('s/encaje.jpg',ims,5,400);print('mira s/encaje.jpg: la rejilla tiene que quedarse pegada a suelo y paredes de un fotograma a otro')

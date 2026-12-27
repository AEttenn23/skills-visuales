import sys;sys.path.insert(0,'/home/claude/bb')
import os;from ch import *;from mathutils import Matrix;import time,os
RES,SP=float(os.environ.get('RS','.5')),int(os.environ.get('SP','10'));sc,m=scene(RES,SP);sc.render.use_persistent_data=True
hm=bpy.data.materials.new('h');hm.use_nodes=True;nt=hm.node_tree;nt.nodes.clear();a=nt.nodes.new('ShaderNodeHoldout');b=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(a.outputs[0],b.inputs[0])
c=[O+x*u_+y*v_-.001*n for x,y in((-3,-1),(8,-1),(8,4),(-3,4))];me=bpy.data.meshes.new('w');me.from_pydata([(p[0],-p[1],-p[2]) for p in c],[],[(0,1,2,3)]);me.materials.append(hm);w=bpy.data.objects.new('w',me);sc.collection.objects.link(w)
for k in('visible_diffuse','visible_glossy','visible_shadow'):setattr(w,k,False)
z=np.load('/home/claude/vid/pose2.npz');z9=np.load('/home/claude/vid/pose10.npz');F={int(f):i for i,f in enumerate(z['f'])};F9={int(f):i for i,f in enumerate(z9['f'])};R75=np.stack([u_,v_,-n],1);tp=np.load('/home/claude/vid/bb/topo.npz');D=np.diag([1,-1,-1.])
from scipy.ndimage import gaussian_filter1d as g1
C=np.load('/home/claude/vid/pre.npz')['C'];BN=np.load('/home/claude/vid/bones.npy',allow_pickle=True).item();YA=[]
A3=np.diag([1,1,-1.])
for t in range(27,81):
    R=z['R'][F[t]]@A3;x=np.array([(C[t-26][0]-540)/1500*.64,(C[t-26][1]-960)/1500*.64,.64]);q=R.T@(x-z['t'][F[t]]);YA.append(np.degrees(np.arctan2(q[2]-.5,q[0]-1.45)))
YA=g1(np.array(YA),3.);CE=[float(q) for q in os.environ.get('CE','1.62,.98,.42').split(',')];DR=float(os.environ.get('DR','.022'));DY=float(os.environ.get('DY','0'));B0=np.stack([u_,v_,n],1)
YK=float(os.environ.get('YK',YA[68-27]));S_=float(os.environ.get('SZ','.66'))
c68=(BN[68]['DEF-spine.003']@np.array([0,.09,1.2,1]))[:3];DES=(O+B0@np.array(CE))-place(c68[None],YK,S_,0,0,0)
def pon(V,t):      # anclado: un solo giro y un solo punto para todo el plano; solo se mueve lo que mueve su animacion
    return place(V,YK,S_,0,0,0)+DES
for t in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
    OD=os.environ.get('OD','/home/claude/vid/b7');out=f'{OD}/r{t:03d}.png'
    if os.path.exists(out):continue
    q=time.time();OD=os.environ.get('OD','/home/claude/vid/b7');P=pon(np.load(f'/home/claude/vid/bb/v{t:03d}.npy').astype(float),t);np.save(f'{OD}/p{t:03d}.npy',((P-O)@np.stack([u_,v_,n],1)).astype(np.float32))
    me=bpy.data.meshes.new('p');me.from_pydata((P*[1,-1,-1]).tolist(),[],tp['T'].tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',tp['U'].ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(m);o=bpy.data.objects.new('p',me);sc.collection.objects.link(o)
    R,tt=z9['R'][F9[t]],z9['t'][F9[t]];A=R@R75.T;B_=tt-A@O     # cam75 -> cam t
    M=np.eye(4);M[:3,:3]=D@A.T@D;M[:3,3]=D@(-A.T@B_);sc.camera.matrix_world=Matrix(M.tolist())
    shot(sc,out,'Raw','16');bpy.data.objects.remove(o);bpy.data.meshes.remove(me);print('R',t,round(time.time()-q,1),flush=True)

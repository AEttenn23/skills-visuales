import sys;sys.path.insert(0,'/home/claude/bb')
from ch import *;from mathutils import Matrix;import time,os
RES,SP=.5,10;sc,m=scene(RES,SP);sc.render.use_persistent_data=True
hm=bpy.data.materials.new('h');hm.use_nodes=True;nt=hm.node_tree;nt.nodes.clear();a=nt.nodes.new('ShaderNodeHoldout');b=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(a.outputs[0],b.inputs[0])
c=[O+x*u_+y*v_-.001*n for x,y in((-3,-1),(8,-1),(8,4),(-3,4))];me=bpy.data.meshes.new('w');me.from_pydata([(p[0],-p[1],-p[2]) for p in c],[],[(0,1,2,3)]);me.materials.append(hm);w=bpy.data.objects.new('w',me);sc.collection.objects.link(w)
for k in('visible_diffuse','visible_glossy','visible_shadow'):setattr(w,k,False)
z=np.load('/home/claude/vid/pose.npz');F={int(f):i for i,f in enumerate(z['f'])};R75=np.stack([u_,v_,-n],1);tp=np.load('/home/claude/vid/bb/topo.npz');D=np.diag([1,-1,-1.])
for t in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
    out=f'/home/claude/vid/bb/r{t:03d}.png'
    if os.path.exists(out):continue
    q=time.time();P=place(np.load(f'/home/claude/vid/bb/v{t:03d}.npy').astype(float),-50,.74,1.42,1.72,.47);np.save(f'/home/claude/vid/bb/p{t:03d}.npy',((P-O)@np.stack([u_,v_,n],1)).astype(np.float32))
    me=bpy.data.meshes.new('p');me.from_pydata((P*[1,-1,-1]).tolist(),[],tp['T'].tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',tp['U'].ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(m);o=bpy.data.objects.new('p',me);sc.collection.objects.link(o)
    R,tt=z['R'][F[t]],z['t'][F[t]];A=R@R75.T;B_=tt-A@O     # cam75 -> cam t
    M=np.eye(4);M[:3,:3]=D@A.T@D;M[:3,3]=D@(-A.T@B_);sc.camera.matrix_world=Matrix(M.tolist())
    shot(sc,out,'Raw','16');bpy.data.objects.remove(o);bpy.data.meshes.remove(me);print('R',t,round(time.time()-q,1),flush=True)

import sys;sys.path.insert(0,'/home/claude/bb')
from ch import *
fr,yaw,s,u,vb,e,res,sp=int(sys.argv[1]),*map(float,sys.argv[2:9])
sc,m=scene(res,int(sp));o,P,T=put(sc,m,fr,yaw=yaw,s=s,u=u,vb=vb,e=e);np.savez('/home/claude/bb/fin.npz',P=P,T=T)
# la pared recorta lo que aun no ha salido
hm=bpy.data.materials.new('h');hm.use_nodes=True;nt=hm.node_tree;nt.nodes.clear();a=nt.nodes.new('ShaderNodeHoldout');b=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(a.outputs[0],b.inputs[0])
c=[O+x*u_+y*v_-.001*n for x,y in((.16,.42),(4,.42),(4,2.45),(.16,2.45))];me=bpy.data.meshes.new('w');me.from_pydata([(p[0],-p[1],-p[2]) for p in c],[],[(0,1,2,3)]);me.materials.append(hm);w=bpy.data.objects.new('w',me);sc.collection.objects.link(w)
for k in('visible_diffuse','visible_glossy','visible_shadow'):setattr(w,k,False)
shot(sc,'/home/claude/bb/beauty.png','Raw','16')

import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],load_ui=False,use_scripts=False)
sc=bpy.data.scenes['Scene.001'];bpy.context.window.scene=sc;names=['body_low.001','pants_low.001','pocket_low.002','pocket_low.003','shoes_low.001'];first=True
for o in sc.objects:
    if o.type in('MESH','EMPTY','LIGHT') and o.name not in names and 'WGT' not in o.name and 'Polvo' not in o.name:o.hide_viewport=True
for t in range(26,90):
    p=36+(t-75)*.8;p=(p-1)%100+1;sc.frame_set(int(p),subframe=p-int(p));dg=bpy.context.evaluated_depsgraph_get();V=[];T=[];U=[];off=0
    for nm in names:
        o=sc.objects[nm].evaluated_get(dg);me=o.to_mesh();v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);V.append(v@M[:3,:3].T+M[:3,3])
        if first:
            me.calc_loop_triangles();q=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',q);T.append(q.reshape(-1,3)+off);l=np.empty_like(q);me.loop_triangles.foreach_get('loops',l);uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers.active.data.foreach_get('uv',uv);U.append(uv.reshape(-1,2)[l])
        off+=len(v);o.to_mesh_clear()
    if first:np.savez('/home/claude/vid/bb/topo.npz',T=np.concatenate(T),U=np.concatenate(U));first=False
    np.save(f'/home/claude/vid/bb/v{t:03d}.npy',np.concatenate(V));print('P',t,round(p,1),flush=True)

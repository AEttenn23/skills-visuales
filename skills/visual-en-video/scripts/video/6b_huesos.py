import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],load_ui=False,use_scripts=False)
sc=bpy.data.scenes['Scene.001'];bpy.context.window.scene=sc
o=sc.objects['body_low.001'];arm=[m.object for m in o.modifiers if m.type=='ARMATURE'];print('ARM',arm,o.parent)
a=arm[0] or o.parent;vg={g.name:i for i,g in enumerate(o.vertex_groups)}
H=[b.name for b in a.data.bones if any(k in b.name.lower() for k in('head','neck','spine','toe','chest','foot'))and b.name in vg];print(H)
for b in H:
    B=a.data.bones[b];print(b,'rest head',np.round(B.head_local,2),'tail',np.round(B.tail_local,2))
print('arm mw',np.round(np.array(a.matrix_world),2).tolist())
for q in sc.objects:
    if q.type=='MESH' and ('shoe' in q.name or q.name=='body_low.001'):
        v=np.array([x.co for x in q.data.vertices]);print(q.name,v.min(0).round(2),v.max(0).round(2),q.visible_get())
np.savez('/home/claude/vid/headrest.npz',v=np.array([x.co for x in o.data.vertices]))
hb=[b for b in H if 'head' in b.lower() or b.endswith('006')][-1:] or H[-1:];out={}
for t in range(26,90):
    p=(36+(t-75)*.8-1)%100+1;sc.frame_set(int(p),subframe=p-int(p));dg=bpy.context.evaluated_depsgraph_get();ae=a.evaluated_get(dg)
    out[t]={b:np.array(ae.matrix_world@ae.pose.bones[b].matrix@a.data.bones[b].matrix_local.inverted()) for b in H}
np.save('/home/claude/vid/bones.npy',out,allow_pickle=True)

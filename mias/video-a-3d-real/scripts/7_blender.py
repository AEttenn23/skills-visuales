#!/usr/bin/env python3
"""ficha + texturas -> out/<nombre>.blend y .fbx.   7_blender.py [render FOTOGRAMA ...] tambien saca s/comparar.jpg (video arriba, 3D abajo)"""
import math
from comun import *
import bpy,bmesh
from mathutils import Matrix
u=ESC;A2=WU*u/2;PIT=PASO*u;N=NM;LEN=PIT*N;D=json.load(open('cam.json'));base=np.array(D['base']);NOM=CFG['nombre'];n=len(PROF)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
def col(q): c=bpy.data.collections.new(q);sc.collection.children.link(c);return c
cT,cG,cX,cL,cC=[col(q) for q in ('TUNEL','GEMELO','EXTERIOR','LUCES','CAMARAS')]
CON=[(x/12.92) if x<=.04045 else ((x+.055)/1.055)**2.4 for x in base[::-1]];pbsdf=lambda m:next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def mat(name,img=None,floor=False,joints=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nn=nt.nodes;L=nt.links.new;b=pbsdf(m);geo=nn.new('ShaderNodeNewGeometry')
    def nz(s,d): k=nn.new('ShaderNodeTexNoise');k.inputs['Scale'].default_value=s;k.inputs['Detail'].default_value=d;L(geo.outputs['Position'],k.inputs['Vector']);return k.outputs[0]
    def mt(op,a,b_=None,c=None):
        k=nn.new('ShaderNodeMath');k.operation=op
        for i,q in enumerate((a,b_,c)):
            if q is None: continue
            if isinstance(q,(int,float)): k.inputs[i].default_value=q
            else: L(q,k.inputs[i])
        return k.outputs[0]
    def ramp(f,p0,p1,c0=None,c1=None):
        r=nn.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position,e[1].position=p0,p1
        if c0: e[0].color,e[1].color=c0+[1],c1+[1]
        L(f,r.inputs[0]);return r.outputs[0]
    bu=nn.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.45 if floor else .22;bu.inputs['Distance'].default_value=.006 if floor else .003;L(nz(55,8),bu.inputs['Height'])
    if img:
        t=nn.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath('out/tex/'+img));t.extension='EXTEND';L(t.outputs[0],b.inputs['Base Color']);b2=nn.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.08;b2.inputs['Distance'].default_value=.002;L(t.outputs[0],b2.inputs['Height']);L(b2.outputs[0],bu.inputs['Normal']);b.inputs['Roughness'].default_value=.72
    else:
        f=.62 if floor else 1;out=ramp(mt('MULTIPLY_ADD',nz(.9,6),.55,mt('MULTIPLY',nz(6,8),.45)),.3,.72,[c*f*.62 for c in CON],[c*f*1.12 for c in CON])
        if joints:
            sp=nn.new('ShaderNodeSeparateXYZ');L(geo.outputs['Position'],sp.inputs[0]);cerca=mt('MAXIMUM',mt('SUBTRACT',1,mt('DIVIDE',mt('PINGPONG',sp.outputs[1],PIT/2),.22)),0);mx=nn.new('ShaderNodeMixRGB');mx.inputs[2].default_value=[CON[0]*.33,CON[1]*.27,CON[2]*.2,1];L(mt('MULTIPLY',cerca,ramp(nz(3.2,5),.5,.68)),mx.inputs[0]);L(out,mx.inputs[1]);out=mx.outputs[0]
        L(out,b.inputs['Base Color']);b.inputs['Base Color'].default_value=[c*(.5 if floor else .85) for c in CON]+[1];b.inputs['Roughness'].default_value=.8
    L(bu.outputs[0],b.inputs['Normal']);return m
MC=mat('Hormigon',joints=True);MF=mat('Suelo',floor=True);MM={s:[mat(f'Muro_{q}_{i}',f'muro_{q}_{i}.jpg') for i in (1,2)] if s in LADOS else [MC,MC] for s,q in (('L','izq'),('R','dcho'))}
MJ=bpy.data.materials.new('Junta');MJ.use_nodes=True;pbsdf(MJ).inputs['Base Color'].default_value=(.13,.12,.105,1)
PR=[(A2-a*u,(h-ZS)*u) for a,h in PROF];inner=PR+[(-x,z) for x,z in PR[::-1]];tv=[0];[tv.append(tv[-1]+q/TT) for q in SEG];ztop=PR[-1][1];zmid=ztop/2
ex=CFG.get('exterior',{});o_=ex.get('pared_u',.3)*u;ot=ztop+ex.get('techo_u',.29)*u;ch=ex.get('chaflan_u',.2)*u;xo=A2+o_-.002;ob=-.24
pl=[(xo,ob),(xo,PR[1][1] if n>2 else zmid),(xo,ot-ch),(xo-ch,ot)];cu=np.linspace(0,3,n);outer=[(float(np.interp(c,range(4),[p[0] for p in pl])),float(np.interp(c,range(4),[p[1] for p in pl]))) for c in cu];outer+=[(-x,z) for x,z in outer[::-1]]
def link(me,cc,mats,dx=0):
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(me.name,me);o.location.x=dx;cc.objects.link(o);return o
def module(k,cc,dx=0,name='Modulo',plain=False):
    bm=bmesh.new();uv=bm.loops.layers.uv.new('UV');g,b=.0012,.007;ys=[(k*PIT+g,b),(k*PIT+g+b,0),((k+1)*PIT-g-b,0),((k+1)*PIT-g,b)];nv=2*n
    V=[[bm.verts.new((x+math.copysign(d*.8,x),y,z+(d if z>zmid else -d)*.8)) for x,z in inner] for y,d in ys];O=[[bm.verts.new((x,y,z)) for x,z in outer] for y in (ys[0][0],ys[3][0])]
    def Fa(vs,mi,uvs=None):
        f=bm.faces.new(vs);f.material_index=mi
        for l,q in zip(f.loops,uvs or []): l[uv].uv=q
    for r in range(3):
        for i in range(nv-1):
            vs=[V[r][i],V[r][i+1],V[r+1][i+1],V[r+1][i]];y0,y1=ys[r][0],ys[r+1][0]
            if plain or i==n-1: Fa(vs,2);continue
            if i<n-1: s0,s1,t0,t1,mi=1-y0/LEN,1-y1/LEN,tv[i],tv[i+1],1
            else: a=nv-1-i;s0,s1,t0,t1,mi=y0/LEN,y1/LEN,tv[a],tv[a-1],0
            h=0 if (s0+s1)/2<.5 else 1;q=lambda s:(s-.5*h)*2;Fa(vs,mi,[(q(s0),t0),(q(s0),t1),(q(s1),t1),(q(s1),t0)])
    for Vi,Oo in ((V[0],O[0]),(V[3],O[1])):
        for i in range(nv-1): Fa([Oo[i],Oo[i+1],Vi[i+1],Vi[i]],2)
        Fa([Oo[0],Vi[0],Vi[-1],Oo[-1]],2)
    for i in range(nv): Fa([O[0][i],O[1][i],O[1][(i+1)%nv],O[0][(i+1)%nv]],2)
    for r in range(3): Fa([V[r][0],V[r+1][0],V[r+1][-1],V[r][-1]],2)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(f'{name}_{k+1:02d}');bm.to_mesh(me);h=0 if (k+.5)/N<.5 else 1;link(me,cc,[MC]*3 if plain else [MM['L'][h],MM['R'][1-h],MC],dx)
def ring(k,cc,dx=0):
    bm=bmesh.new();a=[bm.verts.new((x+math.copysign(.006,x),k*PIT,z+(.006 if z>zmid else -.006))) for x,z in inner];b=[bm.verts.new((x,k*PIT,z)) for x,z in outer]
    for i in range(2*n-1): bm.faces.new([a[i],a[i+1],b[i+1],b[i]])
    me=bpy.data.meshes.new(f'Junta_{k:02d}');bm.to_mesh(me);link(me,cc,[MJ],dx)
def box(q,x0,x1,y0,y1,z0,z1,cc): me=bpy.data.meshes.new(q);me.from_pydata([(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);link(me,cc,[MF])
DX=(WU*u+2*o_) if CFG.get('gemelo') else None   # N par: la textura se parte por la mitad en una junta
if N%2: raise SystemExit('n_modulos debe ser par (la textura se parte en 2 mitades)')
for cc,dx,nm in [(cT,0,'Modulo')]+([(cG,DX,'Gemelo')] if DX else []):
    for k in range(N): module(k,cc,dx,nm,dx!=0)
    for k in range(1,N): ring(k,cc,dx)
    box('Suelo' if not dx else 'Suelo_gemelo',dx-PR[0][0]-.01,dx+PR[0][0]+.01,-.02,LEN+.02,-.05,.002,cc)
if CFG.get('explanada',True):
    for q,y0,y1 in (('Explanada_entrada',-9,-.02),('Explanada_salida',LEN+.02,LEN+8)): box(q,-6,6+(DX or 0),y0,y1,-.05,-.004,cX)
de=CFG.get('decal_portal')
if de:
    l0,l1=de['lat'];h0,h1=de['alto'];x0,x1=A2-l1*u,A2-l0*u;me=bpy.data.meshes.new('Decal_portal');me.from_pydata([(x0,-.0015,(h0-ZS)*u),(x1,-.0015,(h0-ZS)*u),(x1,-.0015,(h1-ZS)*u),(x0,-.0015,(h1-ZS)*u)],[],[(0,1,2,3)])
    for l,q in zip(me.uv_layers.new(name='UV').data,[(0,0),(1,0),(1,1),(0,1)]): l.uv=q
    link(me,cT,[mat('Decal_portal','decal_portal.jpg')])
R=sc.render;R.resolution_x,R.resolution_y=W0,H0;fr_=SF['fps'];R.fps=round(fr_);R.fps_base=round(fr_)/fr_;sc.frame_start,sc.frame_end=1,SF['frames']
def camd(q): c=bpy.data.cameras.new(q);c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=F/H0*24;c.clip_start=.03;o=bpy.data.objects.new(q,c);cC.objects.link(o);return o
ct=camd('Cam_video_real');ct.rotation_mode='QUATERNION';prev=None
for f in sorted(map(int,D['cam'])):
    p,q=D['cam'][str(f)];q=Matrix(q).to_quaternion()
    if prev and prev.dot(q)<0: q.negate()
    prev=q.copy();ct.location=p;ct.rotation_quaternion=q;ct.keyframe_insert('location',frame=f);ct.keyframe_insert('rotation_quaternion',frame=f)
cr=camd('Cam_recorrido');cr.rotation_euler=(math.pi/2,0,0)
for f,y in ((1,-4.5),(int(20*fr_),LEN-3)): cr.location=(0,y,1.5);cr.keyframe_insert('location',frame=f)
def luz(q,t,e,loc,c,**k):
    l=bpy.data.lights.new(q,t);l.energy=e;l.color=c;o=bpy.data.objects.new(q,l);o.location=loc;cL.objects.link(o)
    for a,b in k.items(): setattr(l,a,b)
    return o
for q,p in (('Linterna_video',ct),('Linterna_recorrido',cr)): o=luz(q,'SPOT',190,(.03,.05,0),(.86,.93,1),spot_size=math.radians(135),spot_blend=1,shadow_soft_size=.02);o.parent=p;o.hide_render=o.hide_viewport=p is cr
for q,y,a in (('Luz_entrada',-5,55),('Luz_salida',LEN+4,-55)): luz(q,'AREA',60,(0,y,4.5),(1,.9,.72),size=3).rotation_euler=(math.radians(a),0,0)
for i in range(5): o=luz(f'Ambiente_{i+1}','AREA',9,(0,LEN*(i+.5)/5,ztop-.05),(1,.97,.92),shape='RECTANGLE',size=.6,size_y=4);o.hide_render=o.hide_viewport=True
w=bpy.data.worlds.new('Noche');sc.world=w;w.use_nodes=True;next(x for x in w.node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(.02,.03,.055,1)
sc.camera=ct;R.engine='CYCLES';sc.cycles.samples=128;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX'
bpy.data.texts.new('LEEME').write(f"""{NOM}: metros reales. Interior {WU*u:.2f} x {ztop:.2f} m, {N} modulos de {PIT:.3f} m = {LEN:.1f} m. Entrada en Y=0.
Cam_video_real: camara del video fotograma a fotograma; pon el video de fondo y casa. Cam_recorrido: travelling limpio.
Linterna_* va con cada camara (enciende solo la que uses). Ambiente_*: luz general, apagada.""")
out=os.path.abspath(f'out/{NOM}');bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True)
bpy.ops.export_scene.fbx(filepath=out+'.fbx',path_mode='COPY',embed_textures=True,object_types={'MESH','CAMERA','EMPTY'},bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False)
print(f'{out}.blend | {WU*u:.2f} x {ztop:.2f} x {LEN:.1f} m | Blender {bpy.app.version_string}')
if len(sys.argv)>2 and sys.argv[1]=='render':
    sc.cycles.samples=24;R.resolution_percentage=33;R.image_settings.file_format='PNG';a,b=[],[]
    for f in map(int,sys.argv[2:]): sc.frame_set(f);R.filepath=os.path.abspath(f's/rn{f}.png');bpy.ops.render.render(write_still=True);a.append((f'video {f}',aclara(lin(f),.7)));b.append((f'3D {f}',R.filepath))
    hoja('s/comparar.jpg',a+b,len(a),380)

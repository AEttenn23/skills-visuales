import bpy,sys,numpy as np,math
sys.path.insert(0,'/home/claude/bb');from geo import *
from mathutils import Matrix,Vector
def scene(res,samples):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.render.resolution_x=int(1080*res);sc.render.resolution_y=int(1920*res);sc.render.film_transparent=True
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.26,.36,1);w.node_tree.nodes['Background'].inputs[1].default_value=.16
    c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=1500/1920*24;c.clip_start=.05;sc.collection.objects.link(cam);sc.camera=cam
    T=lambda p:Vector((p[0],-p[1],-p[2]))
    def area(p,to,sx,sy,col,e):
        l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.color=col;l.energy=e;o=bpy.data.objects.new('a',l);o.location=T(p);o.rotation_euler=(T(to)-T(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;sc.collection.objects.link(o)
    W=lambda u,v,e:O+u*u_+v*v_+e*n
    ce=W(1.5,1.3,.6)
    area(W(1.0,1.5,.03),W(1.0,1.5,2),1.0,1.3,(1,.035,.02),95)       # teles rojas detras
    area(W(2.6,1.5,.10),ce,.8,1.6,(1,.04,.025),110)
    area(W(1.4,.03,.10),W(1.4,2,.5),2.4,.10,(1,.88,.70),34)         # tubo del techo
    area(W(2.6,.7,2.0),ce,.5,1.0,(.62,.80,1),48)                    # luz fria del local, lado camara
    area(W(.2,1.0,1.2),ce,.4,1.2,(.55,1,.70),10)                    # contra verde del visual
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    def tx(k,cs):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/home/claude/bb/tex/Image_Texture.{k}.png');t.image.colorspace_settings.name=cs;return t.outputs[0]
    L=nt.links;L.new(tx('004','sRGB'),b.inputs['Base Color']);L.new(tx('002','Non-Color'),b.inputs['Roughness']);nm=nt.nodes.new('ShaderNodeNormalMap');L.new(tx('003','Non-Color'),nm.inputs['Color']);L.new(nm.outputs[0],b.inputs['Normal'])
    return sc,m
def put(sc,m,fr,**k):
    z=np.load(f'/home/claude/bb/pose/{fr:03d}.npz');P=place(z['V'].astype(float),**k);me=bpy.data.meshes.new('p');me.from_pydata((P*[1,-1,-1]).tolist(),[],z['T'].tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',z['U'].ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(m)
    o=bpy.data.objects.new('p',me);sc.collection.objects.link(o);return o,P,z['T']
def shot(sc,path,view='Standard',depth='8'):
    sc.view_settings.view_transform=view;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth=depth;sc.render.filepath=path;bpy.ops.render.render(write_still=True)

#!/usr/bin/env python3
"""Video -> fotogramas SDR nitidos + reconstruccion de camaras (SfM).
uso: 1_sfm.py VIDEO CARPETA [--focal PX] [--desde N --hasta N] [--paso 5]
Una sola pasada: calcula la focal con un trozo corto y mete mas fotogramas donde la camara se mueve rapido.
Salida: all/%04d.jpg (fotograma n = n en Blender), im/, sharp.json, sfm/<k>/, sfm.json, sfm_informe.txt"""
import argparse,glob,json,os,shutil,subprocess,time
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
a=argparse.ArgumentParser(); a.add_argument('video');a.add_argument('dir');a.add_argument('--focal',type=float);a.add_argument('--k1',type=float,default=0.)
a.add_argument('--desde',type=int,default=1);a.add_argument('--hasta',type=int,default=10**9);a.add_argument('--paso',type=int,default=5);a=a.parse_args()
import pycolmap as pc
T0=time.time(); say=lambda *x:print(f'[{time.time()-T0:5.0f}s]',*x,flush=True)
video=os.path.abspath(a.video); os.makedirs(a.dir,exist_ok=True); os.chdir(a.dir); NT=os.cpu_count() or 2
for d in ('all','im','s'): os.makedirs(d,exist_ok=True)
pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,color_transfer','-of','json',video]))['streams'][0]
n,d=map(int,pr['r_frame_rate'].split('/')); fps=n/d
if not glob.glob('all/*.jpg'):
    hdr=pr.get('color_transfer') in ('arib-std-b67','smpte2084')   # el iPhone graba HLG: sin esto los colores salen lavados
    vf='zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=clip,zscale=t=bt709:m=bt709:r=pc,format=yuvj420p' if hdr else 'format=yuvj420p'
    subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-vf',vf,'-fps_mode','passthrough','-q:v','2','all/%04d.jpg'],check=True)
fs=sorted(glob.glob('all/*.jpg')); N=len(fs); H,W=cv2.imread(fs[0]).shape[:2]; say(N,'fotogramas',W,'x',H,'fps',round(fps,3))
def nit(p):
    g=cv2.imread(p,cv2.IMREAD_REDUCED_GRAYSCALE_4); return float(cv2.Laplacian(cv2.GaussianBlur(g,(3,3),0),cv2.CV_32F).var()),cv2.resize(g,(W//8,H//8),interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(NT) as e: r=list(e.map(nit,fs))
sh=[[x[0]] for x in r]; json.dump(sh,open('sharp.json','w')); small=[x[1] for x in r]
i0,i1=a.desde-1,min(N,a.hasta)
# movimiento de imagen -> densidad de fotogramas
mv=np.zeros(N)
for i in range(i0+2,i1,2):
    f=cv2.calcOpticalFlowFarneback(small[i-2],small[i],None,.5,3,21,2,5,1.1,0); mv[i-1:i+1]=np.median(np.hypot(f[...,0],f[...,1]))*8/2
sel=[];i=i0
while i<i1:
    m=np.median(mv[i:i+a.paso]); st=min(a.paso,max(2,a.paso//2)) if m>W*.012 else a.paso
    sel.append(max(range(i,min(i+st,i1)),key=lambda j:sh[j][0])); i+=st
sel=sorted(set(sel)); say('elegidos',len(sel),'| px/fotograma p50',np.median(mv[i0:i1]).round(1),'p95',np.percentile(mv[i0:i1],95).round(1))
cl=cv2.createCLAHE(4,(8,8))   # imprescindible en sitios oscuros
for f in glob.glob('im/*.jpg'): os.remove(f)
for k in sel: cv2.imwrite('im/'+os.path.basename(fs[k]),cl.apply(cv2.imread(fs[k],0)),[1,95])
def go(db,names,focal,k1,out,refine):
    if os.path.exists(db): os.remove(db)
    shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
    ro=pc.ImageReaderOptions(); ro.camera_model='SIMPLE_RADIAL'
    ro.camera_params=f'{focal},{W/2},{H/2},{k1}'
    eo=pc.FeatureExtractionOptions(); eo.max_image_size=1200; eo.sift.max_num_features=3000; eo.sift.peak_threshold=.003; eo.num_threads=NT; eo.use_gpu=False
    pc.extract_features(db,'im',image_names=names,camera_mode=pc.CameraMode.SINGLE,reader_options=ro,extraction_options=eo); say('  puntos')
    mo=pc.FeatureMatchingOptions(); mo.use_gpu=False; mo.num_threads=NT
    so=pc.SequentialPairingOptions(); so.overlap=14; so.quadratic_overlap=True; so.loop_detection=False
    pc.match_sequential(db,matching_options=mo,pairing_options=so); say('  parejas')
    o=pc.IncrementalPipelineOptions(); o.num_threads=NT; o.ba_refine_focal_length=refine; o.ba_refine_extra_params=refine; o.ba_refine_principal_point=False
    o.min_model_size=8; o.multiple_models=True; o.max_num_models=20; o.ba_global_frames_ratio=1.4; o.ba_global_points_ratio=1.4
    m=o.mapper; m.abs_pose_min_num_inliers=15; m.abs_pose_min_inlier_ratio=.12; m.init_min_num_inliers=60; m.init_min_tri_angle=6; m.abs_pose_max_error=10; m.filter_max_reproj_error=5
    return pc.incremental_mapping(db,'im',out,options=o)
names=[os.path.basename(fs[k]) for k in sel]; focal,k1=a.focal,a.k1
if not focal:   # trozo con mas detalle y movimiento moderado
    w=min(70,len(names)); sc=[sum(np.log(sh[k][0]+1) for k in sel[j:j+w])-sum(mv[k]>W*.02 for k in sel[j:j+w])*3 for j in range(len(sel)-w+1)]; j=int(np.argmax(sc))
    r=go('dbf.db',names[j:j+w],.65*max(W,H),0,'sfm_focal',True)
    if not r: raise SystemExit('No salio la focal: repite con --focal PX (iPhone vertical 1080x1920: ~872 con el 0.5x, ~1500 con el 1x)')
    m=max(r.values(),key=lambda m:m.num_reg_images()); focal,k1=[float(list(m.cameras.values())[0].params[i]) for i in (0,3)]; say('focal',round(focal,1),'k1',round(k1,4))
r=go('db.db',names,focal,k1,'sfm',False)
inf=[]
for k,m in sorted(r.items()):
    q=sorted(int(i.name[:-4]) for i in m.images.values()); inf.append(dict(k=k,n=len(q),desde=q[0],hasta=q[-1],puntos=m.num_points3D(),huecos=[(x,y) for x,y in zip(q,q[1:]) if y-x>12]))
json.dump(dict(video=video,focal=focal,k1=k1,W=W,H=H,fps=fps,frames=N,modelos=inf),open('sfm.json','w'),indent=1)
cub=len({int(i.name[:-4]) for m in r.values() for i in m.images.values()})
t='\n'.join(f"modelo {x['k']}: {x['n']} img, fotogramas {x['desde']}-{x['hasta']}, {x['puntos']} puntos, huecos {x['huecos']}" for x in inf)+f'\ncubierto {cub}/{len(names)} | focal {focal:.1f} k1 {k1:.4f}'
open('sfm_informe.txt','w').write(t); print(t); say('hecho')

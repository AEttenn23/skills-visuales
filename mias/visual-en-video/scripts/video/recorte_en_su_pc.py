import sys,os,subprocess,time,zipfile,io,urllib.request,traceback
D=os.path.dirname(os.path.abspath(__file__));L=os.path.join(D,"libs");lg=open(os.path.join(D,"registro.txt"),"a",buffering=1)
def p(*a):lg.write(time.strftime("%H:%M:%S ")+" ".join(map(str,a))+"\n")
try:
    if not os.path.isdir(os.path.join(L,"onnxruntime")):
        r=subprocess.run([sys.executable,"-m","pip","install","--no-input","--disable-pip-version-check","--target",L,"onnxruntime-directml","pillow","numpy"],capture_output=True,text=True,errors="replace",creationflags=0x08000000);p("pip",r.returncode,r.stdout[-300:],r.stderr[-600:])
    M=os.path.join(D,"BiRefNet-matting-epoch_100.onnx")
    if not os.path.exists(M):
        urllib.request.urlretrieve("https://github.com/ZhengPeng7/BiRefNet/releases/download/v1/BiRefNet-matting-epoch_100.onnx",M+".part");os.rename(M+".part",M)
    p("modelo",os.path.getsize(M))
    sys.path.insert(0,L)
    import numpy as np,onnxruntime as o;from PIL import Image
    p("ort",o.__version__,o.get_available_providers())
    so=o.SessionOptions();so.enable_mem_pattern=False;so.execution_mode=o.ExecutionMode.ORT_SEQUENTIAL;s=o.InferenceSession(M,so,providers=["CPUExecutionProvider"]);n=s.get_inputs()[0].name;p("listo",s.get_providers())
    z=zipfile.ZipFile(os.path.join(D,"entrada_recorte.zip"));out=zipfile.ZipFile(os.path.join(D,"mascaras.zip"),"w",zipfile.ZIP_STORED)
    for f in sorted(z.namelist(),reverse=True):
        t=time.time();q=np.asarray(Image.open(io.BytesIO(z.read(f))).convert("RGB"),np.float32)/255;q=(q-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225]);a=s.run(None,{n:q.transpose(2,0,1)[None]})[-1][0,0].astype(np.float32);a=a if a.min()>=0 and a.max()<=1 else 1/(1+np.exp(-a));b=io.BytesIO();Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(b,"PNG");out.writestr(f[:-3]+"png",b.getvalue());p(f,round(time.time()-t,2),round(float(a.mean()),3))
    out.close();p("FIN")
except Exception:p("ERROR",traceback.format_exc()[-1500:])

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
sr=48000;D=4.8;N=int(D*sr);t=np.arange(N)/sr;r=np.random.default_rng(3)
rd=lambda p:wavfile.read(p)[1].astype(np.float32)/32768
db=lambda d:10**(d/20);bw=lambda x,f,k,o=2:sosfilt(butter(o,np.array(f)/(sr/2),k,output='sos'),x,axis=0)
iv=lambda *p:np.interp(t,*zip(*p))[:,None]
def norm(x,lv):return x*(db(lv)/np.sqrt((x**2).mean()+1e-9))
def ir(T,lo,hi,sd):       # sala oscura: cola difusa en estereo
    n=int(T*sr);q=np.random.default_rng(sd).normal(0,1,(n,2))*np.exp(-6.9*np.arange(n)/n)[:,None];q=bw(bw(q,hi,'low'),lo,'high');return q/np.sqrt((q**2).sum(0))
conv=lambda x,h:np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in(0,1)],1)
OFF=4.79-2.12                       # el golpe de 4,79 s de la cancion cae en la pierna (2,12); el anterior, al asomar el visual (1,06)
s=rd('snd/song.wav');i0=int((OFF-.3)*sr);s=s[i0:i0+N+int(.3*sr)];P=int(.3*sr)
# --- cancion: limpiar, abrir agudos, apretar y ensuciar
s=bw(s,28,'high');lo=bw(s,150,'low',4);hi=s-lo;lo=np.repeat(lo.mean(1,keepdims=True),2,1)            # grave centrado
air=bw(s,2200,'high');s2=lo*db(1.5)+hi-bw(bw(s,250,'high'),480,'low')*.28+air*db(9)*.75
up=resample_poly(s2/np.abs(s2).max(),4,1,axis=0);sat=resample_poly(np.tanh(up*3.2+.10*up**2),1,4,axis=0)[:len(s2)];sat-=sat.mean(0);s2=s2/np.abs(s2).max()*.62+bw(sat,90,'high')*.26           # calor y armonicos en paralelo
def comp(x,th,ra,at,re):
    e=np.abs(x).max(1);g=np.zeros(len(e));v=0.;a,b=np.exp(-1/(at*sr)),np.exp(-1/(re*sr))
    for i,q in enumerate(e):v=q+(v-q)*(a if q>v else b);g[i]=v
    return x*np.minimum(1,(np.maximum(g,1e-6)/th)**(1/ra-1))[:,None]
s2=comp(s2,.16,3.,.012,.11)
m,sd=s2.mean(1),(s2[:,0]-s2[:,1])/2;sd=bw(sd,180,'high')*1.35;s2=np.stack([m+sd,m-sd],1);s2=norm(s2,-15)
# filtro que se abre: bancos cruzados para que el corte se mueva sin clics
F=[170,300,550,1000,1900,3600,7000,14000];bank=[sosfiltfilt(butter(3,f/(sr/2),'low',output='sos'),s2,axis=0)[P:P+N] for f in F]+[s2[P:P+N]]
fc=np.interp(t,[0,1.0,1.5,1.95,2.09,2.12,2.32,2.46,2.56,2.64,3.55,3.95,4.35,4.8],[0.,.25,2.4,3.4,2.,8,8,3.6,3.9,8,8,4.6,2.4,1.5]);song=sum(b*np.clip(1-np.abs(fc-k),0,1)[:,None] for k,b in enumerate(bank))
song*=db(np.interp(t,[0,.9,1.5,1.72,1.9,2.08,2.115,2.12,3.55,4.0,4.4,4.8],[-9,-8,-4,-9,-13,-20,-20,0,0,-4,-8,-11]))[:,None]
room=ir(.55,200,2600,5);wall=ir(.9,60,500,6);wet=conv(song,room)*iv((0,.10),(2.1,.22),(2.2,.09),(2.45,.20),(2.65,.10),(3.5,.12),(4.1,.24),(4.8,.20))+conv(song,wall)*iv((0,.38),(1.2,.25),(1.9,0),(3.5,0),(4.2,.30),(4.8,.40))
pan=np.interp(t,[0,1.0,2.0,2.3,3.5,4.2,4.8],[.35,.45,.2,0.,0.,-.35,-.45]);song=(song+wet)*np.stack([1-.55*pan,1+.18*pan],1)        # viene de su lado y se abre al entrar
# --- calle real, que se queda fuera
c=rd('snd/calle.wav')[:N];c=np.pad(c,((0,N-len(c)),(0,0)));c=norm(bw(c,90,'high'),-25)*iv((0,1),(1.0,1),(1.6,.55),(2.05,.12),(2.12,.05),(3.5,.06),(4.1,.65),(4.8,1.05))
# --- electricidad del tubo
fl=np.repeat(r.random(int(D*60)+2)>.22,sr//60)[:N];fl=bw(fl.astype(float)[:,None],220,'low',1)[:,0]
h=sum(np.sin(2*np.pi*100*k*t+k)/k**.75 for k in(1,2,3,5,7,9,12,17,24));h=np.tanh(h*1.4)*(.35+.65*fl)+bw(r.normal(0,1,(N,1)),5000,'high')[:,0]*fl*.10
hum=norm(np.stack([h*.55,h],1),-20)*iv((0,0),(.85,0),(1.05,.55),(1.55,1),(1.8,1.15),(2.1,1.2),(2.125,.12),(3.4,.10),(3.7,.35),(4.1,.12),(4.5,0))
# --- golpe, aspiracion y metal
def put(x,at,g):
    o=np.zeros((N,2));i=int(at*sr);k=min(len(x),N-i);o[i:i+k]=x[:k];return o*db(g)
n=int(1.0*sr);k=np.arange(n)/sr;f=34+72*np.exp(-k/.055);b=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-k/.26);b=np.tanh(b*2.2)*.8;cl=bw(r.normal(0,1,(n,2)),[900,7000],'band')*np.exp(-k/.018)[:,None]*.35;hit=b[:,None]+cl;hit=hit+conv(hit,ir(.8,120,1800,8))*.25
n=int(.52*sr);k=np.arange(n)/n;sw=bw(r.normal(0,1,(n,2)),[500,6500],'band')*(k**3.2)[:,None];sw[-240:]*=np.linspace(1,0,240)[:,None]
n=int(.62*sr);k=np.arange(n)/sr;met=sum(np.stack([np.sin(2*np.pi*q*k+p),np.sin(2*np.pi*q*1.003*k+p*1.7)],1)*np.exp(-k/d)[:,None]*g for q,p,d,g in((311,0,.9,.5),(466,1,.8,.42),(739,2,.6,.34),(1187,.4,.45,.26),(1873,1.3,.3,.18),(2960,2.1,.2,.1)));met=np.tanh(met*1.2)*np.minimum(k/.006,1)[:,None];met=met+conv(met,ir(.6,300,5000,9))*.5
fx=put(hit,1.06,-19)+put(hit,2.12,-9.5)+put(sw,2.12-.52,-15)+put(met,2.645,-21)
for at in(1.32,1.45,1.58,1.60,1.79,2.38,2.41,2.91,2.94,3.62,3.66,3.71):       # chispas
    n=int(.03*sr);q=bw(r.normal(0,1,(n,2)),3500,'high')*np.exp(-np.arange(n)/(sr*.004))[:,None];p=r.uniform(.2,1);fx+=put(q*np.array([1-p,1]),at,-17+r.uniform(-4,2))
for at,g_,L_ in((1.06,-13,.09),(1.19,-15,.07),(1.27,-18,.05),(1.36,-20,.04)):       # las teles al encender, igual que en la imagen
    n=int(L_*sr);k=np.arange(n)/sr;q=np.tanh(3*np.sign(np.sin(2*np.pi*100*k))*np.abs(np.sin(2*np.pi*100*k))**.3+bw(r.normal(0,1,(n,1)),2500,'high')[:,0]*1.5)*np.exp(-k/(L_*.35));q=bw(q[:,None],180,'high');fx+=put(q*np.array([.45,1.]),at,g_)
x=song+c+hum*db(-3)+fx
# --- master: bus, limitador con anticipacion y -14 LUFS
x=comp(x,.32,2.,.02,.12);x*=1.
def lim(x,ce):
    u=np.abs(resample_poly(x,4,1,axis=0)).max(1);u=u[:len(x)*4].reshape(-1,4).max(1);g=np.minimum(1,ce/np.maximum(u,1e-6));w=int(.004*sr);from scipy.ndimage import minimum_filter1d as mf,uniform_filter1d as uf;g=uf(mf(g,2*w+1),w);return x*g[:,None]
import subprocess,re
g=1.
for _ in range(4):
    y=lim(x*g,db(-1.3));y[:96]*=np.linspace(0,1,96)[:,None];y[-4800:]*=np.linspace(1,0,4800)[:,None]**.7;wavfile.write('snd/mix2.wav',sr,(np.clip(y,-1,1)*32767).astype(np.int16))
    o=subprocess.run('ffmpeg -hide_banner -i snd/mix2.wav -af ebur128=peak=true -f null -',shell=True,capture_output=True,text=True).stderr;L=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]);pk=re.findall(r'Peak:\s+(-?[\d.]+)',o)[-1];print('LUFS',L,'TP',pk,'g',round(g,2));g*=db(-13.8-L)

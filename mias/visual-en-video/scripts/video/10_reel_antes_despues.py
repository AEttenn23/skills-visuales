import sys;sys.path.insert(0,'/home/claude')
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.io import wavfile
import subprocess,glob
A=15;fp=subprocess.run(['fc-match','-f','%{file}|%{index}','Inter:weight=205'],capture_output=True,text=True).stdout.split('|');print(fp)
def rot(l):
    f=ImageFont.truetype(fp[0],78,index=int(fp[1])&0xffff)
    im=Image.new('L',(1080,1920));d=ImageDraw.Draw(im)
    for i,q in enumerate(l):d.text((540,330+i*92),q,font=f,fill=255,anchor='mm')
    a=np.asarray(im,np.float32)/255;s=np.asarray(im.filter(ImageFilter.GaussianBlur(14)),np.float32)/255;return a[...,None],np.clip(s*1.1,0,.55)[...,None]
from sdr import sdr
RW=np.memmap('vid/all.raw',np.uint16,'r').reshape(-1,1920,1080,3)
T1=rot(['esto es una tienda','de vending 24 h']);T2=rot(['la tienda','de vending 24 h'])
n=0
for d,T in(('vid/fin9',T1),('vid/src',T2)):
    for t in range(A,120):
        i=cv2.imread(f'{d}/{t:03d}.png').astype(np.float32) if d!='vid/src' else np.clip(sdr(np.asarray(RW[t],np.float32)/65535,.68)[...,::-1],0,1).astype(np.float32)*255;i=i*(1-T[1])*(1-T[0])+245*T[0];cv2.imwrite(f'vid/ad/{n:03d}.png',i.round().astype(np.uint8),[16,1]);n+=1
sr,m=wavfile.read('snd/mix2.wav');_,c=wavfile.read('snd/calle.wav');m=m/32768.;c=c/32768.;k=int(A/25*sr);L=105*1920
p=lambda x:np.pad(x[k:k+L],((0,max(0,L-len(x[k:k+L]))),(0,0)));m,c=p(m),p(c);c=c*10**(-23/20)/np.sqrt((c**2).mean());c=np.tanh(c*1.2)/1.2
r=np.linspace(0,1,480)[:,None]
for x in(m,c):x[:480]*=r;x[-480:]*=r[::-1]
wavfile.write('snd/ad.wav',sr,(np.clip(np.concatenate([m,c]),-1,1)*32767).astype(np.int16));print(n)

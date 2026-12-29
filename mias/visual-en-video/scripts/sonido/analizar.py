import numpy as np
from scipy.io import wavfile
from scipy.signal import stft,find_peaks
sr,x=wavfile.read('snd/song.wav');x=x.astype(np.float32)/32768;m=x.mean(1);print(x.shape,'rms',np.sqrt((m**2).mean()),'estereo',np.corrcoef(x[:,0],x[:,1])[0,1])
f,t,Z=stft(m,sr,nperseg=2048,noverlap=2048-480);S=np.abs(Z);dt=480/sr
B=dict(sub=(30,90),bajo=(90,250),medio=(250,2000),alto=(2000,6000),aire=(6000,16000));on={}
for k,(a,b) in B.items():
    e=np.log1p(200*S[(f>=a)&(f<b)].mean(0));d=np.maximum(np.diff(e,prepend=e[0]),0);on[k]=d;p,_=find_peaks(d,height=d.max()*.35,distance=8);print(k,'nivel',S[(f>=a)&(f<b)].mean().round(5),[(round(t[i],2),round(float(d[i]/d.max()),2)) for i in p][:40])
o=sum(on.values());ac=np.correlate(o-o.mean(),o-o.mean(),'full')[len(o)-1:];l=np.arange(len(ac))*dt;q=[(round(60/l[i],1),round(float(ac[i]/ac[0]),2)) for i in find_peaks(ac)[0] if .25<l[i]<1.2 and ac[i]/ac[0]>.12];print('bpm',q)

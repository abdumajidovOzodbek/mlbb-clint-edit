import numpy as np,os
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from plan5 import *
sr=48000; N=round(NFR/60*sr); V='../v4/'; r,x=wavfile.read(V+'song.wav'); assert r==sr; x=x.astype(float)/(32768 if x.dtype.kind=='i' else 1)
i0=int(round(SONG0*sr)); mus=x[i0:i0+N].copy(); mus=np.pad(mus,((0,N-len(mus)),(0,0))); mus/=abs(mus).max()
out=np.zeros((N+3*sr,2)); at=lambda g:int(round((g+PRE)*S*sr))
def load(p):
    r,y=wavfile.read(V+p+'.wav'); y=y.astype(float)/(32768 if y.dtype.kind=='i' else 1); y=y if y.ndim>1 else np.repeat(y[:,None],2,1); return y/max(1e-6,abs(y).max())
def put(p,g,v,off=0.,lp=None,cut=None):
    y=load(p); y=sosfilt(butter(2,lp,'low',fs=sr,output='sos'),y,axis=0) if lp else y
    if cut: y=y[:int(cut*sr)].copy(); y[-2400:]*=np.linspace(1,0,2400)[:,None]
    a=at(g)-int(off*sr); s=max(0,-a); a=max(a,0); m=min(len(y)-s,len(out)-a); out[a:a+m]+=y[s:s+m]*v
D=np.ones(N)
def duck(g,d,w=.28): a=at(g); n=min(int(w*sr),N-a); D[a:a+n]=np.minimum(D[a:a+n],1-d*np.linspace(1,0,n)**.7)
for (s,k,num,big) in KILLS:                 # the match's own sound for every kill; a low thump only on the big ones
    put(f'sfx/game{num}',k,.62 if num==1 else (.50 if big else .42),.22,cut=1.5)
    if big and num>1: put('sfx/boom',k,.34,lp=160)
    if num>1: duck(k,.20 if big else .13)
for s in SH:
    if s['tr']: put('sfx/whoosh',s['a'],.10,.2)
put('sfx/boom',120,.34,lp=200); put('sfx/victory',123.4,.50); duck(123.4,.15,.5); put('sfx/boom',128,.26,lp=160)
y=mus*D[:,None]*.82+out[:N]; f=int(5*S*sr); y[-f:]*=np.linspace(1,0,f)[:,None]**1.3; y[:240]*=np.linspace(0,1,240)[:,None]; y=np.tanh(y*.95)/np.tanh(.95)
wavfile.write('mix5.wav',sr,(y/abs(y).max()*.72).astype(np.float32)); print('ok',N/sr)

import numpy as np,os; from scipy.io import wavfile; from plan4 import *
sr=48000; N=round(NFR/60*sr); r,x=wavfile.read('song.wav'); assert r==sr; x=x.astype(float)/(32768 if x.dtype.kind=='i' else 1); i0=int(SONG0*sr); mus=x[i0:i0+N].copy(); mus=np.pad(mus,((0,N-len(mus)),(0,0))); p0=abs(mus).max(); mus/=p0
out=np.zeros((N+3*sr,2)); at=lambda b:int(round(b*S*sr))
def load(n):
    p=f'el/{n}.wav' if os.path.exists(f'el/{n}.wav') else f'sfx/{n}.wav'; r,y=wavfile.read(p); y=y.astype(float)/(32768 if y.dtype.kind=='i' else 1); y=y if y.ndim>1 else np.repeat(y[:,None],2,1); return y/max(1e-6,abs(y).max())
def put(n,b,g,off=0.): y=load(n); a=at(b)-int(off*sr); s0=max(0,-a); a=max(a,0); m=min(len(y)-s0,len(out)-a); out[a:a+m]+=y[s0:s0+m]*g
G={}                                                    # real game sound around the kills, taken from the v2 mix's clean effects track if present
for i,b in enumerate((0,2,4,6,8,11)): put(f'load{i}',b,.42 if b%4==0 else .34)
put('whoosh',12,.24,.2); put('cock',16,.55,.05); put('shot',19,.85); put('bullet',20,.38); put('glass',24,.42); put('glass',88,.40); put('glass',136,.30)
for s in SH:
    if s['num']: put(f"game{s['num']}",s['a']+s['k'],.46,.22)
    if s['num']: put('boom',s['a']+s['k'],.42 if s['big'] else .30); put('shot',s['a']+s['k'],.20 if s['big'] else .14)
    if s['tr'] in('L','R','zoom','spin') and s['i']: put('whoosh',s['a'],.17,.2)
put('boom',136,.55); put('boom',140,.3); put('victory',140,.5); put('boom',148,.55); put('shot',148,.22); put('cases',148.6,.20); put('boom',152,.38)
if os.path.exists('el/v1.wav'): put('v1',.55,.95); put('v2',8.45,.95); put('v3',20.35,.85); put('v4',154.2,.9); put('spin',11.05,.34)
D=np.ones(N)
def duck(b,d,w=.30): a=at(b); n=min(int(w*sr),N-a); D[a:a+n]=np.minimum(D[a:a+n],1-d*np.linspace(1,0,n)**.7)
for s in SH:
    if s['num']: duck(s['a']+s['k'],.20)
duck(19,.45,.5); duck(136,.25); duck(148,.35,.5)
if os.path.exists('el/v1.wav'):
    for b,d in((.4,1.15),(8.3,1.15),(154,1.0)):
        a=at(b); n=int(d*sr); n=min(n,N-a); D[a:a+n]=np.minimum(D[a:a+n],1-.55*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(.08*sr)))
y=mus*D[:,None]*.80+out[:N]; f=int(.7*sr); y[-f:]*=np.linspace(1,0,f)[:,None]**1.3; y[:120]*=np.linspace(0,1,120)[:,None]; y=np.tanh(y*.95)/np.tanh(.95)
print('peak',abs(y).max(),'len',N/sr); wavfile.write('mix4.wav',sr,(y/abs(y).max()*.72).astype(np.float32))

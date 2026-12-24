import subprocess,numpy as np; from scipy.io import wavfile; from scipy.signal import fftconvolve; sr=48000
def rd(p,af=''): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def trim(x,a,b=None,fi=.003,fo=.05): x=x[int(a*sr):int(b*sr) if b else None].copy(); n=int(fi*sr); x[:n]*=np.linspace(0,1,n)[:,None]; n=int(fo*sr); x[-n:]*=np.linspace(1,0,n)[:,None]; return x
nm=lambda x:x/abs(x).max()
def mine(n): r,y=wavfile.read(f'sfx/{n}.wav'); y=y.astype(float); return nm(y if y.ndim>1 else np.repeat(y[:,None],2,1))
def lay(*L):
    n=max(len(x) for x,_ in L); o=np.zeros((n,2))
    for x,g in L: o[:len(x)]+=x*g
    return nm(o)
sv=lambda n,x:wavfile.write(f'el/{n}.wav',sr,nm(x).astype(np.float32)*.95)
V='highpass=f=70,equalizer=f=140:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1:g=4,acompressor=threshold=-24dB:ratio=5:attack=4:release=90:makeup=4'
rg=np.random.default_rng(2); t=np.arange(int(1.1*sr))/sr; ir=rg.standard_normal((len(t),2))*np.exp(-t/.22)[:,None]; ir/=np.sqrt((ir**2).sum(0))
for n,p,a,b,af in(('v1','v1_1',.05,1.14,''),('v2','v2_2',.10,1.42,''),('v3','v3_2',.22,1.08,',atempo=1.14'),('v4','v4_0',.15,1.05,'')):
    x=nm(trim(rd(f'el/raw_{p}.mp3',V),a,b)) 
    if af: wavfile.write('el/_t.wav',sr,x.astype(np.float32)); x=nm(rd('el/_t.wav',af[1:]))
    y=np.zeros((len(x)+len(ir)-1,2)); y[:len(x)]=x; sv(n,y+.13*nm(np.column_stack([fftconvolve(x[:,c],ir[:,c]) for c in(0,1)])))
for i in range(6): p=1+.03*((i*7)%5-2); q=rd('el/raw_load_1.mp3',f'asetrate={int(48000*p)},aresample=48000' ); q=trim(q,.07/p,.4); sv(f'load{i}',lay((nm(q),.8),(mine(f'load{i}'),.7)))
c=nm(trim(rd('el/raw_cock_1.mp3'),.005,.25)); z=np.zeros((int(.5*sr),2)); z[:len(c)]+=c*.7; k=int(.055*sr); z[k:k+len(c)]+=c; sv('cock',lay((nm(z),.9),(mine('cock'),.6)))
sv('shot',lay((nm(trim(rd('el/raw_shot_1.mp3'),.0,None)),1.),(mine('shot'),.75))); sv('glass',lay((nm(trim(rd('el/raw_glass_1.mp3'),.0,None)),1.),(mine('glass'),.5)))
sv('bullet',trim(rd('el/raw_bullet_1.mp3'),.0,1.1,fo=.3)); sv('cases',trim(rd('el/raw_cases_1.mp3'),.08,1.7,fo=.3)); sv('spin',trim(rd('el/raw_spin_1.mp3'),.02,1.1))

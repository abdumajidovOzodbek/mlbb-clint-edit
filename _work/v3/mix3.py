import numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
R='/home/user/mlbb-clint-edit/'; sr=44100; B=2/3; N0=int(54.5*B*sr); N=round(52*B*sr); import glob
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss','12.02','-t',str(54.5*B+.1),'-i',glob.glob(R+'cyrenii*.m4a')[0],'-map','0:a','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
mus=np.zeros((N0,2)); mus[:min(N0,len(x))]=x[:N0]
sr2,old=wavfile.read(R+'_work/mix2.wav'); old=old.astype(float)*2; assert sr2==sr and len(old)==N0,(sr2,len(old),N0)
KS=[2,4,6,8,11,16,20,22,26,29,32,36,40,44]; duck=np.ones(N0)
for b in KS: a=int(b*B*sr); n=min(int(.35*sr),N0-a); duck[a:a+n]=np.minimum(duck[a:a+n],1-.22*np.linspace(1,0,n))
i=lambda b:int(round(b*B*sr))
fx=old-mus*duck[:,None]*.85                       # exact recovery of the game sounds + effects from the v2 mix
q=fx[i(.3):i(1.6)]; print('residual in silent part (should be ~0): %.5f   music rms %.3f'%(np.sqrt((q**2).mean()),np.sqrt((mus[i(.3):i(1.6)]**2).mean())))
def fade(y,a=.004,b=.05):
    y=y.copy(); m,n=int(a*sr),int(b*sr); y[:m]*=np.linspace(0,1,m)[:,None]; y[-n:]*=np.linspace(1,0,n)[:,None]; return y
out=np.zeros((N+sr,2)); out[:i(48)]=fx[:i(48)]; out[:400]=0; out[i(1.0):i(1.7)]*=1
def put(y,b): a=i(b); n=min(len(y),len(out)-a); out[a:a+n]+=y[:n]
put(fade(fx[i(36):i(37)-2000])*1.05,0)               # hook: the GODLIKE hit
v=fade(fx[i(48.35)-int(.0*sr):i(50.2)],.004,.2); put(v,48.4)
put(fade(fx[i(52.15):i(53.6)],.004,.25),50.1)
rng=np.random.default_rng(3)
def boom(b,g,f0=36):
    t=np.arange(int(.9*sr))/sr; y=np.sin(2*np.pi*np.cumsum(f0+75*np.exp(-t/.05))/sr)*np.exp(-t/.24)*g; ck=rng.standard_normal(len(t))*np.exp(-t/.006)*g*.35; put(np.repeat((y+ck)[:,None],2,1),b)
for b,g in((0,.34),(8,.20),(22,.22),(26,.14),(44,.24),(50.1,.22)): boom(b,g)
def whoosh(b,g,pan):
    n=int(.36*sr); t=np.linspace(0,1,n); env=np.where(t<.45,(t/.45)**2.5,np.exp(-(t-.45)/.13)); z=rng.standard_normal(n); lo=sosfilt(butter(2,[250,1400],'band',fs=sr,output='sos'),z); hi=sosfilt(butter(2,[1200,6500],'band',fs=sr,output='sos'),z)
    z=(lo*1.5*(1-env)+hi*env)*env*g; p=.5+pan*.35*(2*t-1); a=i(b)-int(.45*n); a=max(a,0); out[a:a+n]+=np.column_stack([z*(1-p),z*p])*1.6
whoosh(1,.15,-1); whoosh(50,.13,0); whoosh(51.85,.10,1)
D=np.ones(N); 
for b in [0]+KS+[46]: a=i(b); n=min(int(.35*sr),N-a); D[a:a+n]=np.minimum(D[a:a+n],1-.24*np.linspace(1,0,n))
y=mus[:N]*D[:,None]*.85+out[:N]; y[:90]*=np.linspace(0,1,90)[:,None]; y[-500:]*=np.linspace(1,0,500)[:,None]     # no fade out: loops on the bar
print('peak %.2f'%abs(y).max(),'len',N/sr); wavfile.write('mix3.wav',sr,(y*.5).astype(np.float32))

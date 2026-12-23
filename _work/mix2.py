import numpy as np, subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
sr=44100; B=2/3; N=int(54.5*B*sr)
def load(f,ss,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',f,'-map','0:a','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
import glob
mus=load(glob.glob('../cyrenii*.m4a')[0],12.02,54.5*B+.1)[:N]; m=np.zeros((N,2)); m[:len(mus)]=mus
G='../video to edit/IMG_5481.MP4'; fx=np.zeros((N,2)); duck=np.ones(N)
def add(beat,K,pre,post,g):
    x=load(G,K-pre,pre+post)*g; n=len(x); a,b=int(.04*sr),int(.2*sr)
    x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]
    i=int(beat*B*sr-pre*sr); j=max(0,-i); i=max(i,0); e=min(N,i+n-j); fx[i:e]+=x[j:j+e-i]
KS=[(2,360.18),(4,384.18),(6,387.75),(8,390.58),(11,540.58),(16,681.22),(20,689.25),(22,692.43),(26,712.22),(29,798.70),(32,839.15),(36,853.50),(40,873.85),(44,892.05)]
for i,(b,K) in enumerate(KS):
    gap=(KS[i+1][0]-b)*B if i+1<len(KS) else 1.3
    add(b,K,.2,min(1.6,gap-.05),1.15)
    a=int(b*B*sr); n=min(int(.35*sr),N-a); duck[a:a+n]=np.minimum(duck[a:a+n],1-.22*np.linspace(1,0,n))
add(46,907.77,.3,1.6,1.3); add(48.35,911.0,.3,1.0,1.1); add(50.6,912.87,.1,.9,1.0); add(52.15,917.2,.1,.9,1.1)
rng=np.random.default_rng(1)
def boom(b,g):
    t=np.arange(int(.9*sr))/sr; ph=2*np.pi*np.cumsum(38+60*np.exp(-t/.07))/sr; x=np.sin(ph)*np.exp(-t/.28)*g; i=int(b*B*sr); e=min(N,i+len(x)); fx[i:e]+=x[:e-i,None]
boom(16,.38); boom(36,.22); boom(40,.22); boom(46,.45)
n=int(2.2*sr); t=np.linspace(0,1,n); ns=sosfilt(butter(2,[700,7000],'band',fs=sr,output='sos'),rng.standard_normal(n))*t**3*.13; e=int(16*B*sr); fx[e-n:e]+=ns[:,None]
def whoosh(b,g,pan):                                   # filtered-noise sweep peaking on the cut
    n=int(.42*sr); t=np.linspace(0,1,n); env=np.where(t<.45,(t/.45)**2.5,np.exp(-(t-.45)/.13)); x=rng.standard_normal(n); lo=sosfilt(butter(2,[250,1400],'band',fs=sr,output='sos'),x); hi=sosfilt(butter(2,[1200,6500],'band',fs=sr,output='sos'),x)
    x=(lo*1.5*(1-env)+hi*env)*env*g; p=.5+pan*.35*(2*t-1); i=int(b*B*sr-.45*n); fx[i:i+n]+=np.column_stack([x*(1-p),x*p])*1.6
for b,p in((3,-1),(5,1),(7,0),(10,0),(12,0),(18,1),(21,-1),(24,0),(28,0),(30,1),(33,-1),(37,-1),(41,0),(42,0),(45,0),(50.3,0),(52.2,0)): whoosh(b,.16 if b!=12 else .10,p)
y=m*duck[:,None]*.85+fx; f=int(1.6*sr); y[-f:]*=np.linspace(1,0,f)[:,None]**1.5; y[:400]*=np.linspace(0,1,400)[:,None]
print('music rms %.3f fx rms %.3f peak %.2f'%(np.sqrt((m**2).mean()),np.sqrt((fx**2).mean()),abs(y).max()))
wavfile.write('mix2.wav',sr,(y*.5).astype(np.float32))

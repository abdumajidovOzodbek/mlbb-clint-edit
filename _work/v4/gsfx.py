import numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
import os
R='/home/user/mlbb-clint-edit/'; sr=44100; B=2/3; N0=int(54.5*B*sr); N=round(52*B*sr); import glob
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss','12.02','-t',str(54.5*B+.1),'-i',glob.glob(R+'cyrenii*.m4a')[0],'-map','0:a','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
mus=np.zeros((N0,2)); mus[:min(N0,len(x))]=x[:N0]
sr2,old=wavfile.read(R+'_work/mix2.wav'); old=old.astype(float)*2; assert sr2==sr and len(old)==N0,(sr2,len(old),N0)
KS=[2,4,6,8,11,16,20,22,26,29,32,36,40,44]; duck=np.ones(N0)
for b in KS: a=int(b*B*sr); n=min(int(.35*sr),N0-a); duck[a:a+n]=np.minimum(duck[a:a+n],1-.22*np.linspace(1,0,n))
i=lambda b:int(round(b*B*sr))
fx=old-mus*duck[:,None]*.85                       # exact recovery of the game sounds + effects from the v2 mix
q=fx[i(.3):i(1.6)]; print('residual in silent part (should be ~0): %.5f   music rms %.3f'%(np.sqrt((q**2).mean()),np.sqrt((mus[i(.3):i(1.6)]**2).mean())))

from scipy.signal import resample_poly
for j,b in enumerate(KS):
    a=i(b)-int(.22*sr); e=min(a+int(1.55*sr),i(48)); y=fx[max(a,0):e].copy(); m=int(.03*sr); y[:m]*=np.linspace(0,1,m)[:,None]; m=int(.25*sr); y[-m:]*=np.linspace(1,0,m)[:,None]; y=resample_poly(y,160,147,axis=0); print(j+1,round(abs(y).max(),3),round(float(np.sqrt((y**2).mean())),4)); wavfile.write(f'sfx/game{j+1}.wav',48000,y.astype(np.float32))
v=resample_poly(fx[i(48.35):i(50.2)],160,147,axis=0); wavfile.write('sfx/victory.wav',48000,v.astype(np.float32))

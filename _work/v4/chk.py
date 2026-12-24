import subprocess,numpy as np,glob,json,re
from el import K; from scipy.io import wavfile
for p in sorted(glob.glob('el/raw_*.mp3')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); m=abs(x).max(1); e=np.sqrt(np.convolve((x.mean(1))**2,np.ones(480)/480,'same')); pk=e.max(); on=np.flatnonzero(e>pk*.06); a,b=on[0],on[-1]
    d=e[::240]; ons=[round(i*.005,2) for i in range(4,len(d)-1) if d[i]>pk*.25 and d[i]>1.9*d[i-4] and d[i]>=d[i-1:i+2].max()*.8]; o=[]; [o.append(t) for t in ons if not o or t-o[-1]>.05]
    S=abs(np.fft.rfft(x.mean(1)))**2; f=np.fft.rfftfreq(len(x),1/48000); lo=S[f<150].sum()/S.sum(); t=''
    if re.search('raw_v',p): t=json.loads(subprocess.run(['curl','-s','-H','@-','-F','model_id=scribe_v1','-F','file=@'+p,'https://api.elevenlabs.io/v1/speech-to-text'],input=('xi-api-key: '+K).encode(),capture_output=True).stdout).get('text')
    print(p[7:-4],'len %.2f start %.2f end %.2f peakAt %.2f max %.2f low%% %.0f'%(len(x)/48000,a/48000,b/48000,e.argmax()/48000,m.max(),lo*100),'onsets',o[:8],t or '')

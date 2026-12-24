# do the picture hits line up with the music? compare frame-change spikes at the planned kill times with the audio onsets in the finished file
import subprocess,numpy as np; from plan4 import *
F='out/Clint_V4_Phonk_16x9_1440p.mp4'; w,h=128,72
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F,'-vf',f'scale={w}:{h}','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(float)
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','song.wav','-ac','1','-ar','6000','-f','f32le','-'],capture_output=True).stdout,np.float32); f=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F,'-ac','1','-ar','6000','-f','f32le','-'],capture_output=True).stdout,np.float32)
seg=m[int(SONG0*6000)-600:int(SONG0*6000)+6000*26]; c=np.correlate(seg,f[6000*5:6000*15],'valid'); print('music offset in file (ms, should be 0): %.1f'%((c.argmax()-600-6000*5)/6)); d=np.abs(np.diff(v,axis=0)).mean((1,2)); print('frames',len(v),'frozen pairs',int((d<.02).sum()))
for s in SH:
    if s['num']: t=(s['a']+s['k'])*S; k=int(round(t*60)); a=max(k-5,0); j=a+int(d[a:k+4].argmax())+1; print(s['num'],'%.3fs frame %+d'%(t,j-k),end=' | ')

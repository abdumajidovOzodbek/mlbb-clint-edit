import subprocess,numpy as np,wave,sys
sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b'); from warp import inv
R='/tmp/claude-0/s/865274369941/scratchpad/n1/'; SR=48000
def ld(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
SH=443/60; L=26.87+SH; N=int(L*SR); m=np.zeros((N,2)); s=ld(R+'ref.wav')
# song 16 beats longer: play to a beat near 17.2 s, then go on from the same beat 4 bars earlier (short crossfade just before the beat)
BT=.4612; J=int((.192+37*BT-.014)*SR); K=int(round(16*BT*SR)); X=int(.016*SR); f=np.linspace(0,1,X)[:,None]; a=s[:J+X].copy(); a[J:]=a[J:]*np.sqrt(1-f)+s[J-K:J-K+X]*np.sqrt(f); s=np.concatenate([a,s[J-K+X:]])[:N]; m[:len(s)]+=s
rms=np.sqrt((s**2).mean()); print('song rms',round(20*np.log10(rms),1),'peak',np.abs(s).max())
S={}
def pk(a):   # moment of the loudest attack
    e=np.sqrt(np.convolve((a**2).sum(1),np.ones(480)/480,'same')); return int(np.argmax(e>.7*e.max()))
sfx=np.zeros((N,2)); trig=np.zeros(N)
def put(n,t,db,at='hit',rate=1.0,pan=0):
    if n not in S: a=ld(f'{R}sfx/{n}.mp3'); S[n]=a/np.abs(a).max()
    a=S[n]
    if rate!=1: i=np.arange(0,len(a)-1,rate); a=np.stack([np.interp(i,np.arange(len(a)),a[:,c]) for c in(0,1)],1)
    o={'hit':pk(a),'start':0,'end':len(a)}[at]; i=int(t*SR)-o; a=a*10**(db/20)*np.array([1-max(0,pan),1+min(0,pan)])
    if i<0: a=a[-i:]; i=0
    a=a[:N-i]; f=min(len(a),480); a=a.copy(); a[-f:]*=np.linspace(1,0,f)[:,None]; sfx[i:i+len(a)]+=a
T3=4.40
put('swing',2.01,-15); put('clash1',2.40,-12); put('slam',2.40,-15,rate=1.15); put('swing',3.24,-16,rate=1.1); put('swing',3.73,-15); put('clash2',4.09,-12)
put('suck',4.36,-10,'end'); put('whoosh',4.46,-8)
put('rumble',4.45,-17,'start'); put('thunder',T3+.34,-13,rate=1.1); put('thunder',T3+1.31,-11)
put('whoosh',T3+1.90,-9,rate=1.05); put('slam',T3+2.09,-3); put('hit',T3+2.09,-9)
for t,n,p in((2.95,'clash1',-.2),(3.68,'clash2',.2),(4.30,'clash1',.1)): put('swing',T3+t,-12,rate=1.0+.1*p,pan=p)
for t,n,p in((3.08,'clash1',-.2),(3.83,'clash2',.2),(4.42,'clash1',.1)): put(n,T3+t,-7,pan=p)
put('suck',T3+5.05,-9,'end'); put('hit',T3+5.07,-2); put('slam',T3+5.07,-7,rate=.9); put('wall',T3+5.53,-8,pan=.3); put('slowmo',T3+5.70,-13,'start')
put('thunder',T3+inv(6.38),-13,rate=.9); put('thunder',T3+inv(7.53),-14); put('whoosh',T3+7.20,-12,rate=.95); put('slam',T3+7.55,-12,rate=1.1)
put('swing',T3+8.62,-13,rate=.8); put('slam',T3+9.02,-10,rate=1.25); put('whoosh',T3+9.10,-9,rate=.9); put('swing',T3+10.68,-8,rate=.95); put('suck',15.22,-8,'end',rate=.8)
put('slam',15.24,-3); put('hit',15.27,-9); put('clash2',16.92,-9); put('whoosh',18.17,-13); put('clash1',18.35,-8); put('slam',18.35,-13,rate=1.2); put('swing',19.9,-16); put('slam',21.15,-13); put('hit',21.65,-13); put('swing',23.25,-13); put('hit',23.60,-8); put('slam',23.60,-12,rate=1.1)
E=SH
put('swing',E+18.45,-16,rate=.9); put('swing',E+19.6,-16,rate=.85); put('clash1',E+21.12,-20)
put('whoosh',E+20.37,-10)
put('slam',E+22.40+.93,-10,rate=.95); put('clash2',E+22.40+.93,-16); put('whoosh',E+22.50,-15,rate=.9); put('thunder',E+22.6,-14,rate=.85)
# duck the song a little under the loudest effects only
e=np.sqrt(np.convolve((sfx**2).sum(1),np.ones(2400)/2400,'same')); g=1-.26*np.clip(e/.35,0,1); g=np.convolve(g,np.ones(1200)/1200,'same'); g[:1200]=1
x=m*g[:,None]*.86+sfx*.62; p0=int((26.3+SH)*SR); x[p0:]*=np.linspace(1,0,N-p0)[:,None]
x=np.tanh(x*1.05)/np.tanh(1.05); x*=.93/np.abs(x).max()
w=wave.open(R+'mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); print('ok',np.abs(x).max())

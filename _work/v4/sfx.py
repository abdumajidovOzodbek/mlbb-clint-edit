# self-made sounds: revolver clicks, hammer, gunshot, glass, whoosh, boom
import numpy as np; from scipy.io import wavfile; from scipy.signal import butter,sosfilt,fftconvolve
sr=48000; rg=np.random.default_rng(1)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=sr,output='sos'),x)
T=lambda d:np.arange(int(d*sr))/sr; N=lambda t:rg.standard_normal(len(t))
def ring(t,F,D,A): return sum(a*np.sin(2*np.pi*f*t+rg.uniform(0,6))*np.exp(-t/d) for f,d,a in zip(F,D,A))
def room(x,d=.5,g=.25): t=T(d*1.6); h=np.column_stack([bp(N(t),200,6000)*np.exp(-t/(d/4)) for _ in(0,1)]); h/=np.sqrt((h**2).sum(0)); L=len(x)+len(t)-1; y=np.zeros((L,2)); y[:len(x)]+=x[:,None]; return y+g*np.column_stack([fftconvolve(x,h[:,c]) for c in(0,1)])
def save(n,y): y=y/abs(y).max()*.9; wavfile.write(f'sfx/{n}.wav',sr,y.astype(np.float32))
t=T(.35)
for i in range(6): j=1+.05*rg.uniform(-1,1); x=bp(N(t),1500,9000)*np.exp(-t/.004)*.9+ring(t,[1850*j,3120*j,4730*j,6900*j],[.035,.028,.02,.012],[.5,.4,.3,.2])+np.sin(2*np.pi*(95*t+40*.02*(1-np.exp(-t/.02))))*np.exp(-t/.05)*.9; d=int(.028*sr); y=x.copy(); y[d:]+=.55*x[:-d]; save(f'load{i}',room(y,.35,.18))
x=np.zeros(int(.5*sr))
for a,g in((0,.7),(.055,1.)): i=int(a*sr); q=T(.4); z=g*(bp(N(q),900,8000)*np.exp(-q/.006)+ring(q,[1320,2480,3900,5600],[.05,.04,.03,.02],[.6,.5,.35,.2])); x[i:i+len(z)]+=z[:len(x)-i]
save('cock',room(x,.4,.2))
t=T(1.8); x=N(t)*np.exp(-t/.012)*1.6+bp(N(t),120,3800)*np.exp(-t/.09)*1.6+lp(N(t),420)*np.exp(-t/.30)*2.4+np.sin(2*np.pi*np.cumsum(42+150*np.exp(-t/.03))/sr)*np.exp(-t/.28)*1.6; save('shot',room(np.tanh(x*1.4),1.6,.45))
t=T(1.6); x=np.zeros(len(t))
for a in np.concatenate([[0,0,.004,.008],rg.exponential(.22,70)]):
    i=int(a*sr)
    if i<len(t)-200: f=rg.uniform(2400,11000); q=t[:len(t)-i]; x[i:]+=np.sin(2*np.pi*f*q)*np.exp(-q/rg.uniform(.01,.07))*rg.uniform(.15,1)*np.exp(-a/.5)
x+=bp(N(t),2500,14000)*np.exp(-t/.05)*1.6; save('glass',room(x,.8,.3))
t=T(.9); x=np.sin(2*np.pi*np.cumsum(38+95*np.exp(-t/.045))/sr)*np.exp(-t/.26)+N(t)*np.exp(-t/.004)*.25; save('boom',np.repeat(np.tanh(1.6*x)[:,None],2,1))
t=T(.40); e=np.where(t<.2,(t/.2)**2.4,np.exp(-(t-.2)/.06)); x=bp(N(t),300,2500)*(1-e*.6)*e+bp(N(t),1500,9000)*e*e; p=np.linspace(.15,.85,len(t)); save('whoosh',np.column_stack([x*(1-p),x*p])*1.4)
t=T(.75); f=np.interp(t,[0,.55,.75],[240,520,1500]); e=np.interp(t,[0,.5,.73,.75],[.15,.4,1,0]); x=(np.sin(2*np.pi*np.cumsum(f)/sr)*.25+bp(N(t),500,5200)*.5*(1+.8*np.sin(2*np.pi*np.cumsum(f/14)/sr)))*e+lp(N(t),90)*3*e; save('bullet',room(x,.5,.2))
t=T(1.0); x=np.zeros(int(1.6*sr))
for a in np.sort(rg.uniform(0,1.1,16)): i=int(a*sr); q=T(.35); j=rg.uniform(.85,1.2); z=ring(q,[3300*j,5200*j,7900*j],[.06,.05,.03],[.5,.4,.3])*rg.uniform(.25,1); x[i:i+len(z)]+=z[:len(x)-i]
save('cases',room(x,.6,.3)); print('ok')

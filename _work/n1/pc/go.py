# renders every missing 3D frame, then builds the finished video. Safe to close and start again.
import os,sys,time,subprocess,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
W,H=[int(x) for x in os.environ.get('RES','2560x1440').split('x')]; RW,RH=[int(x) for x in os.environ.get('RRES','1600x900').split('x')]
SC=[('fight',652),('end1',299),('end2',250)]
if os.environ.get('LIMIT'): SC=[(n,int(os.environ['LIMIT'])) for n,_ in SC]
TOTAL=sum(n for _,n in SC); PY=sys.executable
if os.name=='nt':
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # keep the PC awake while this window is open
def good(p):
    try:
        with open(p,'rb') as f: f.seek(-12,2); return b'IEND' in f.read()
    except OSError: return False
def done(): return sum(len(glob.glob(f'fx/{n}/?????.png')) for n,_ in SC)
def missing(): return [(n,k) for n,c in SC for k in range(c) if not os.path.exists(f'fx/{n}/{k:05d}.png')]
def clean():
    for p in glob.glob('fx/*/*.png'):
        if not good(p): os.remove(p)
def run(nproc,mode):
    os.makedirs('log',exist_ok=True); L=[open(f'log/render_{mode}_{i}.txt','w') for i in range(nproc)]
    P=[subprocess.Popen([PY,'b/render.py',str(i),str(nproc),mode,str(RW),str(RH)]+[f'{n}:{c}' for n,c in SC],stdout=L[i],stderr=subprocess.STDOUT) for i in range(nproc)]
    a=done(); t=time.time()
    try:
        while any(p.poll() is None for p in P):
            time.sleep(5); d=done(); k=d-a
            if k>3: e=(TOTAL-d)*(time.time()-t)/k/60; print(f'\r  3D frames {d}/{TOTAL}   about {e:.0f} min left      ',end='',flush=True)
            else: print(f'\r  3D frames {d}/{TOTAL}   starting... (first frame can take a few minutes)',end='',flush=True)
    except BaseException:
        for p in P: p.kill()
        raise
    print()
print('\n Step 2 of 3: 3D render'); clean()
for nproc,mode in((2,'gpu'),(1,'gpu'),(2,'cpu')):
    m=missing()
    if not m: break
    if mode=='cpu': print('  The graphics card could not be used, so I use the processor (slower).')
    run(nproc,mode); clean()
if missing(): print('  Missing frames:',missing()[:10],'- see the files in the log folder'); sys.exit(1)
print('\n Step 3 of 3: building the video')
import imageio_ffmpeg; FF=imageio_ffmpeg.get_ffmpeg_exe(); env=dict(os.environ,FF=FF,CRF=os.environ.get('CRF','18'),PRE='medium'); N,K=2055,40; os.makedirs('parts',exist_ok=True)
J=[(i,i*N//K,(i+1)*N//K) for i in range(K)]; R={}; bad=0; ok=0; par=max(2,min(8,(os.cpu_count() or 4)//2)) if os.name=='nt' else 4
while J or R:
    while J and len(R)<par:
        i,a,b=J.pop(0); R[i]=subprocess.Popen([PY,'b/edit.py',f'parts/{i:02d}.mp4',str(W),str(H),str(a),str(b),os.environ.get('TD','fx')],env=env)
    for i in list(R):
        c=R[i].poll()
        if c is not None: ok+=c==0; bad+=c!=0; del R[i]; print(f'\r  part {ok}/{K}   ',end='',flush=True)
    time.sleep(.3)
print()
if bad: print('  A part failed.'); sys.exit(1)
open('parts/list.txt','w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(K)))
r=subprocess.run([FF,'-v','error','-y','-f','concat','-safe','0','-i','parts/list.txt','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart','UNDISPUTED_edit_v3.mp4'])
if r.returncode==0: print(f"  size {os.path.getsize('UNDISPUTED_edit_v3.mp4')/1e6:.0f} MB")
sys.exit(r.returncode)

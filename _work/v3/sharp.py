import sys; m=sys.argv[1]; sys.argv=['r3.py',m,'stills']
from r3 import *
o=set(); n=0
for fi in range(NFR):
    b,s,u=seg(fi); kb=s['kb']; kbh=kb is not None and 0<=(u-kb)*B<.4; sh=(.55 if kbh else .85)/FPS/B; ua=max(0,u-sh/2); ub=min(s['n']-1e-4,u+sh/2)
    if kb is not None and u>=kb-1e-6: ua=max(ua,min(kb+1e-6,ub-1e-6))
    elif kb is not None: ub=min(ub,max(kb-1e-6,ua+1e-6))
    q=homo(cam(s,ub))@(np.linalg.inv(homo(cam(s,ua)))@PT); q=q[:2]/q[2]; d=float(np.abs(q-PT[:2]).max())/U
    i,a=src(s,u)
    if d<30:
        n+=1
        for j in((i,i+1) if a else (i,)): o.add(f"{s['clip']}_{j:04d}")
open(f'sharp_{m}.txt','w').write('\n'.join(sorted(o))); print(m,'sharp out frames',n,'source',len(o))

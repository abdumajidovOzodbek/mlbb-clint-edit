import glob,os
from plan import *
F={(p[:-8],int(i)) for p in glob.glob('*_fix.txt') for i in open(p).read().split()}
for n,i in F:
    p=f'up2/{n}_{i:04d}.jpg'
    if os.path.exists(p): os.remove(p)
K=set()
for fi in range(NFR):
    b,s,u=seg(fi); i,a=src(s,u)
    if (s['clip'],i) in F or a and (s['clip'],i+1) in F: K.add(fi//104*104)
for k in K:
    for m in 'vh':
        p=f'ch/{m}{k:04d}.mjpg'
        if os.path.exists(p): os.remove(p)
print(len(F),'source frames,',len(K),'of',-(-NFR//104),'chunks',sorted(K))

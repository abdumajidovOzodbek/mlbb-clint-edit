import sys,os,cv2,numpy as np
from plan import need
n=sys.argv[1]; fr=sorted({i for (c,b),v in need().items() if c==n for i in v}); os.makedirs('cl2',exist_ok=True)
def save(i,o): cv2.imwrite(f'cl2/tmp_{n}_{i}.png',o,[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(f'cl2/tmp_{n}_{i}.png',f'cl2/{n}_{i:04d}.png')
if n in('rank','base'):
    c=cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4'); i=0; F=set(fr)
    while 1:
        ok,f=c.read()
        if not ok: break
        if i in F: save(i,f)
        i+=1
else:
    from clean2 import C2
    c=C2(n)
    for i in fr:
        if not os.path.exists(f'cl2/{n}_{i:04d}.png'): save(i,c.clean(min(i,c.N-1)))
print('done',n,len(fr))

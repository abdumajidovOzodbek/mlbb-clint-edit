import sys,os,cv2
from plan4 import need
n=sys.argv[1]; fr=sorted(need()[n]); N=int(cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4').get(7)); assert fr[-1]<N,(fr[-1],N); ms=[i for i in fr if not os.path.exists(f'cl3/{n}_{i:04d}.png')]
def save(i,o): cv2.imwrite(f'cl2/tmp_{n}_{i}.png',o,[1*16,1]); os.replace(f'cl2/tmp_{n}_{i}.png',f'cl2/{n}_{i:04d}.png')
if ms:
    from clean2 import C2
    c=C2(n)
    for i in ms:
        if not os.path.exists(f'cl2/{n}_{i:04d}.png'): save(i,c.clean(i))
open(f'{n}_fix.txt','w').write(' '.join(map(str,ms))); print('done',n,len(ms),flush=True)

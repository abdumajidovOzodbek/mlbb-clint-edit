import sys,cv2,numpy as np
from clean2 import C2; from plan import need
n=sys.argv[1]; c=C2(n); nd=sorted({i for (q,b),v in need().items() if q==n for i in v}); fx=[i for i in nd if (i in c.ex or 'all' in sys.argv) and i<c.N]
for i in fx: cv2.imwrite(f'cl2/{n}_{i:04d}.png',c.clean(i),[cv2.IMWRITE_PNG_COMPRESSION,1])
open(f'{n}_fix.txt','w').write(' '.join(str(i) for i in nd if any(abs(i-j)<=6 for j in fx))); print(n,len(fx),'cleaned',flush=True)

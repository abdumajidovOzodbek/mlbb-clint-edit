# finds single bad frames: change to both neighbours much larger than the neighbours' own change (flash / pop), per area
import cv2,numpy as np,sys,os
d,n=sys.argv[1],int(sys.argv[2]); cuts={int(x) for x in sys.argv[3].split(',')} if len(sys.argv)>3 else set()
I=[cv2.blur(cv2.imread(f'{d}/{f:05d}.jpg'),(15,15))[::8,::8].astype(np.float32) for f in range(n)]; S=[]; J=[]
for f in range(1,n-2):
    if {f,f+1}&cuts: continue
    a=np.abs(I[f]-I[f-1]).max(2); b=np.abs(I[f+1]-I[f]).max(2); c=np.abs(I[f+1]-I[f-1]).max(2); p=np.minimum(a,b)-c; y,x=np.unravel_index(p.argmax(),p.shape); S.append((round(float(p.max()),1),f,int(x)*8,int(y)*8)); J.append((round(float(a.mean()),2),f))
print(d,'one-frame flashes',sorted(S)[-8:]); print('  biggest whole-picture change',sorted(J)[-5:],'median',sorted(J)[len(J)//2][0])

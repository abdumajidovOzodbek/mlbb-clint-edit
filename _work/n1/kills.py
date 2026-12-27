# every frame of the kill part, frame-to-frame change and how each source frame is made
import sys,os; A=sys.argv; o,a,b=A[1],int(A[2]),int(A[3]); sys.argv=['x','n.jpg','960','540','0','0','px']; sys.path.insert(0,'b'); import edit as E,cv2,numpy as np
for f in range(a,b):
    t=f/60; fn=E.GB if t<16.212 else E.GD if t<16.995 else E.GC; s=fn(t)*60; v=(fn(t+1/120)-fn(t-1/120))*60; cv2.imwrite(f'{o}/{f:05d}.png',np.clip(E.frame(f),0,255).astype(np.uint8)); print(f,round(t,3),'src',round(s,2),'v',round(v,2),'blur' if v>1.35 else 'flow' if v<.93 and .2<s-int(s)<.8 else 'near')

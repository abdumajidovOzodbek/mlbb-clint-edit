import cv2,sys,numpy as np
v,o,a,b,st,k,w=sys.argv[1],sys.argv[2],*[float(x) for x in sys.argv[3:6]],int(sys.argv[6]),int(sys.argv[7])
c=cv2.VideoCapture(v); c.set(1,int(a*60)); I=[]; n=int(a*60); s=int(round(st*60))
while n<b*60:
    ok,f=c.read()
    if not ok: break
    if (n-int(a*60))%s==0: f=cv2.resize(f,(w,w*9//16),interpolation=3); cv2.putText(f,f'{n/60:.2f}',(4,18),0,.5,(0,255,255),1,16); I.append(f)
    n+=1
while len(I)%k: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+k]) for i in range(0,len(I),k)]),[1,90])

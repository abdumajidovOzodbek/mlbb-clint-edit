import numpy as np,cv2,itertools,math
Z=np.load('solve.npz'); G=.08; N=161; c=N//2
def occ(Q,d=0):
    m=np.zeros((N,N),np.uint8); i=np.round(Q/G).astype(int)+c; i=i[(i>=0).all(1)&(i<N).all(1)]; m[i[:,1],i[:,0]]=1; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    return cv2.dilate(m,cv2.getStructuringElement(2,(2*d+1,2*d+1))) if d else m
rot=lambda Q,a: np.stack([Q[:,0]*math.cos(a)-Q[:,1]*math.sin(a),Q[:,0]*math.sin(a)+Q[:,1]*math.cos(a)],1)
H=occ(Z['hero'],2); Y=range(0,360,15); K={}
for n in('martis','gord','sun'):
    for y in Y: K[n,y]=occ(rot(Z[n],math.radians(y)),1)
yy,xx=np.mgrid[0:N,0:N]; X=(xx-c)*G; Yy=(yy-c)*G
W={'martis':(-3.0,-.3),'gord':(2.7,-.9),'sun1':(-2.6,2.3),'sun2':(.5,3.0),'sun3':(3.2,1.7)}
best=None
for order in itertools.permutations(W):
    B=H.copy(); R={}; T=0
    for n in order:
        k=n.rstrip('123'); b=None
        for y in Y:
            m=K[k,y]; hit=cv2.filter2D(B.astype(np.float32),-1,m.astype(np.float32),borderType=0); ys,xs=np.nonzero(m); cx,cy=(xs.mean()-c)*G,(ys.mean()-c)*G; x0,x1=(xs.min()-c)*G,(xs.max()-c)*G; y0,y1=(ys.min()-c)*G,(ys.max()-c)*G
            C=np.hypot(X+cx-W[n][0],(Yy+cy-W[n][1])*1.1)+1.5*np.maximum(0,np.maximum(X+x1-4.3,-4.3-X-x0))+2*np.maximum(0,-1.75-(Yy+y0))+.5*np.maximum(0,Yy+y1-4.2)+(.0 if n!='martis' else 0); C[hit>.5]=99
            j=np.unravel_index(C.argmin(),C.shape)
            if b is None or C[j]<b[0]: b=(C[j],X[j],Yy[j],y,(X[j]+x0,X[j]+x1,Yy[j]+y0,Yy[j]+y1))
        if b[0]>50: T=99; break
        M=np.zeros_like(B); sh=np.float32([[1,0,round(b[1]/G)],[0,1,round(b[2]/G)]]); M=cv2.warpAffine(K[k,b[3]],sh,(N,N),flags=0); B|=M; R[n]=b; T+=b[0]**1.5
    if best is None or T<best[0]: best=(T,order,R,B.copy())
print(round(best[0],2),best[1]); [print(n,'x %.2f y %.2f yaw %d'%r[1:4],'box',np.round(r[4],1),'off',round(float(r[0]),2)) for n,r in best[2].items()]
cv2.imwrite('pv/place.png',cv2.resize(cv2.flip(best[3]*120+H*130,0),(644,644),interpolation=0))

# steady the filled-in button areas over time (camera-compensated, brightness-aware); cl2 -> cl3
import cv2,numpy as np,sys,os,glob
from fit import rect; from clean import path,HZ,CL; from clean2 import SHP,DYN
cv2.setNumThreads(1); SW,SH=1920,888; n=sys.argv[1]; os.makedirs('cl3',exist_ok=True)
ids=sorted(int(p[-8:-4]) for p in glob.glob(f'cl2/{n}_*.png')); I=set(ids); pos=path(n)
AX=[(1593,527),(1472,617),(1382,732),(1230,712)]
ONLY=set(map(int,open(f'{n}_fix.txt').read().split())) if len(sys.argv)>2 else I
Z=np.any([cv2.circle(np.zeros((SH,SW),np.uint8),a,215 if a!=(1485,173) else 85,1,-1)>0 for a in AX+[(1485,173)]]+[v for k,v in SHP.items() if k not in('joy','chat')]+list(DYN.values()),0); c=cv2.VideoCapture(CL+n+'.mp4'); raw={}; t=0; W=6; C={}; B={}
def cl(j):
    if j not in C: C[j]=cv2.imread(f'cl2/{n}_{j:04d}.png'); B[j]=cv2.GaussianBlur(cv2.resize(C[j],(480,222),interpolation=cv2.INTER_AREA),(0,0),4).astype(np.float32)
    return C[j]
R=[]
while 1:
    ok,f=c.read()
    if not ok: break
    if t in I and t in ONLY:
        o=cl(t); m=((cv2.absdiff(o,f).max(2)>2)&Z).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); y,x=np.nonzero(m)
        if len(y)>50:
            G=rect(np.stack([x,y],1).astype(np.float64),HZ)+pos[t]; cur=o[y,x].astype(np.float32); acc=cur.copy(); ws=np.ones(len(y),np.float32); b0=B[t][np.minimum(y//4,221),x//4]
            for j in range(t-W,t+W+1):
                if j==t or j not in I or np.abs(pos[j]-pos[t]).max()>70: continue
                q=cl(j); P=G-pos[j]; yy=P[:,1]/(1-HZ*P[:,1]); w=1+HZ*yy; a=(P[:,0]*w+960).astype(np.float32); b=(yy+444).astype(np.float32); ok=(a>=0)&(a<SW-1)&(b>=0)&(b<SH-1)
                L=len(a); p=(-L)%2048; g=lambda s_,A,E:cv2.remap(s_,np.pad(A,(0,p)).reshape(-1,2048),np.pad(E,(0,p)).reshape(-1,2048),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)[:L]
                v=g(q,a,b).astype(np.float32); d=np.abs(g(B[j],a/4,b/4)-b0).max(1); k=ok*np.exp(-(d/16)**2)*np.exp(-((j-t)/4.5)**2); acc+=v*k[:,None]; ws+=k.astype(np.float32)
            s=o.astype(np.float32).copy(); s[y,x]=acc/ws[:,None]; al=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]*m[...,None]; o=(o*(1-al)+s*al).round().astype(np.uint8)
        cv2.imwrite(f'cl3/tmp_{n}_{t}.png',o,[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(f'cl3/tmp_{n}_{t}.png',f'cl3/{n}_{t:04d}.png')
        for j in [j for j in C if j<t-W-1]: del C[j],B[j]
    t+=1
print('smooth',n,len(ids))

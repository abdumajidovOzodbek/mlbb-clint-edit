"""v4 timeline. Unit = one 16th of the song (S seconds). 0 = 89.632 s of the song, drop at 24."""
import numpy as np
FPS=60; S=60/82.42/4; SONG0=94.0-24*S; TOTAL=163.4; NFR=round(TOTAL*S*FPS)
OFF=dict(first=356.5,triple1=381,unstop=536,triple2=679,mega=707,k10=794,monster=834,godlike=848,legend=864,legend2=889,base=901.5,rank=911)
C=(985,420); SH=[]
def curve(K,k,n,acc,hi,lo,pre):          # seconds of footage at u steps into the shot: slow on every accent, fast in between
    u=np.linspace(0,n,1201); v=np.full(u.shape,hi)
    v=np.where(u<k,pre,v); d=np.zeros_like(u)
    for a,w,g in acc: x=u-a; d=np.maximum(d,g*np.where(x<0,np.exp(-(x/.35)**2),np.exp(-(np.maximum(x-w*.45,0)/(w*.45))**2)))
    v=v*(1-d)+lo*d; t=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2*np.diff(u))])*S; return u,t-np.interp(k,u,t)+K,v
def hit(clip,a,k,b,K,p0,p1,p2,tr,num,big=False,hi=2.0,pre=2.1,lo=.30,**o):      # shot covers steps a..b, kill on step k
    n=b-a; kk=k-a; acc=[(kk,1.7,1.)]+[(x-a,.9,.75) for x in ((k+3,k+6) if b-k>4 else (k+2,)) if x<b-.4]
    u,t,v=curve(K,kk,n,acc,hi,lo,pre); SH.append(dict(clip=clip,a=a,n=n,k=kk,u=u,t=t,v=v,p0=p0,p1=p1,p2=p2,tr=tr,num=num,big=big,acc=[x[0] for x in acc[1:]],**o))
def flat(clip,a,b,t0,t1,p,tr,z,z2,k=None,big=False,**o):
    n=b-a; u=np.linspace(0,n,201); t=np.interp(u,[0,n],[t0,t1]); SH.append(dict(clip=clip,a=a,n=n,k=k,u=u,t=t,v=np.gradient(t,u*S),p0=p,p1=p,p2=p,tr=tr,num=None,big=big,z=z,z2=z2,acc=[],**o))
hit('first',24,24,31,360.18,(1390,440),(1390,440),(1330,430),'glass',1,True,hi=1.5)
hit('triple1',31,34,37,384.18,(1020,400),(1215,350),(1190,370),'L',2,hi=1.7)
hit('triple1',37,40,47,387.75,(1080,420),(1420,400),(1390,400),'R',3,hi=1.35)
hit('triple1',47,50,53,390.58,(1080,400),(1420,370),(1250,390),'zoom',4,True)
hit('unstop',53,56,63,540.58,(1040,410),(1380,370),(1340,370),'L',5,hi=1.6)
hit('triple2',63,66,69,681.20,(1000,430),(1430,340),(1230,390),'spin',6)
hit('triple2',69,72,79,689.25,(960,430),(740,350),(860,400),'R',7)
hit('triple2',79,82,88,692.43,(930,420),(560,350),(660,380),'zoom',8,True,hi=.84)
hit('mega',88,88,95,712.22,(900,390),(900,390),(950,400),'glass',9,True,hi=1.7)
hit('k10',95,98,101,798.70,(960,440),(960,360),(960,390),'R',10)
hit('monster',101,104,111,839.15,(950,430),(950,350),(960,400),'L',11)
hit('godlike',111,114,117,853.50,(1040,420),(1450,340),(1390,360),'zoom',12,True)
hit('legend',117,120,127,873.85,(1020,410),(1450,350),(1440,365),'spin',13,True)
hit('legend2',127,130,133,892.05,(945,440),(905,350),(935,390),'zoom',14,True)
flat('base',133,136,906.45,907.76,(930,400),'L',1.12,1.30)
flat('base',136,140,907.77,908.55,(930,420),None,1.32,1.10,k=0,big=True)
flat('base',140,144,910.50,910.97,(960,430),None,1.14,1.05,k=0)
flat('rank',144,147,917.16,917.72,(620,325),'zoom',1.62,1.44,k=0)
for i,s in enumerate(SH): s['i']=i; s['sg']=1 if i%2 else -1; s['next']=SH[i+1]['tr'] if i+1<len(SH) else None
def seg(b): s=next((q for q in reversed(SH) if b>=q['a']-1e-6),SH[0]); return s,max(0.,min(b-s['a'],s['n']-1e-4))
def src(s,u):
    p=(float(np.interp(u,s['u'],s['t']))-OFF[s['clip']])*FPS; i=int(p+1e-6); a=p-i
    if float(np.interp(u,s['u'],s['v']))>.85: return (i if a<.5 else i+1),0.
    return (i,0.) if a<.08 else (i+1,0.) if a>.92 else (i,a)
FL=[(5,6,'godlike',853.42,853.62,(1450,340)),(9.2,10.2,'legend',873.8,873.98,(1450,350)),(13,13.7,'triple1',390.52,390.66,(1420,370)),(17.2,17.8,'legend2',892.0,892.1,(905,350))]   # gameplay flashes inside the 3D intro
def need():
    R={}
    for fi in range(round(24*S*FPS),round(147*S*FPS)+1):
        s,u=seg(fi/FPS/S); i,a=src(s,u)
        if fi/FPS/S<147: R.setdefault(s['clip'],set()).update((i,i+1) if a else (i,))
    for a,b,c,t0,t1,_ in FL: R[c].update(range(int((t0-OFF[c])*60),int((t1-OFF[c])*60)+2))
    return R
if __name__=='__main__':
    import os; tot=0
    for c,v in need().items(): m=[i for i in v if not os.path.exists(f'../v3/cl3/{c}_{i:04d}.png')]; m2=[i for i in v if not os.path.exists(f'../v3/up2/{c}_{i:04d}.jpg')]; tot+=len(v); print(c,len(v),min(v),max(v),'missing clean',len(m),'missing up',len(m2))
    print(tot,NFR,NFR/60); import cv2
    for c,v in need().items(): print(c,cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{c}.mp4').get(7),end=' ')

import numpy as np
from scipy.interpolate import PchipInterpolator
FPS=60; B=2/3; TOTAL=52
OFF=dict(first=356.5,triple1=381,unstop=536,triple2=679,mega=707,k10=794,monster=834,godlike=848,legend=864,legend2=889,base=901.5,rank=911)
C=(985,420)
def hit(clip,start,n,kb,K,pre,p0,p1,p2,tr,text=None,num=None,big=False,post=.36,**k):
    keys=[(0,K-pre),(kb-.42,K-.14),(kb,K-.02),(kb+.10,K+.035),(kb+.32,K+.20),(kb+.80,K+post),(n,K+post+(n-kb-.80)*B*1.5)]
    return dict(clip=clip,start=start,n=n,kb=kb,keys=keys,p0=p0,p1=p1,p2=p2,tr=tr,text=text,num=num,big=big,**k)
def plain(clip,start,n,a,b,p,tr,z=1.12,z2=None,**k):
    return dict(clip=clip,start=start,n=n,kb=k.pop('kb',None),keys=k.pop('keys',[(0,a),(n,b)]),p0=p,p1=p,p2=p,tr=tr,z=z,z2=z2 or z+.1,text=k.pop('text',None),num=None,big=k.pop('big',False),**k)
S=[
 dict(clip='godlike',start=0,n=1,kb=0,keys=[(0,853.48),(.10,853.535),(.45,853.72),(1,853.95)],p0=(1450,330),p1=(1450,330),p2=(1380,360),tr=None,text=None,num=None,big=True,hook=True),
 hit('first',1,2,1,360.18,.95,C,(1390,440),(1330,430),'L','FIRST KILL',1),
 hit('triple1',3,2,1,384.18,.75,(1020,400),(1215,350),(1190,370),'L',None,2),
 hit('triple1',5,2,1,387.75,.75,(1080,420),(1420,400),(1390,400),'R','DOUBLE KILL',3),
 hit('triple1',7,3,1,390.58,.85,(1080,400),(1420,370),(1250,390),'zoom','TRIPLE KILL',4,True),
 hit('unstop',10,2,1,540.58,.75,(1040,410),(1380,370),(1340,370),'L','UNSTOPPABLE',5),
 dict(clip='triple2',start=12,n=6,kb=4,keys=[(0,679.7),(1.2,680.30),(3.55,681.06),(4,681.20),(4.1,681.255),(4.35,681.45),(4.9,681.68),(6,682.65)],p0=(985,430),p1=(1430,340),p2=(1230,390),tr='R',text=None,num=6,big=True,brk=True),
 hit('triple2',18,3,2,689.25,1.35,(960,430),(740,350),(860,400),'spin','DOUBLE KILL',7),
 hit('triple2',21,3,1,692.43,.85,(930,420),(560,350),(660,380),'L','TRIPLE KILL',8,True),
 hit('mega',24,4,2,712.22,1.8,(1130,430),(900,390),(950,400),'zoom',None,9),
 hit('k10',28,2,1,798.70,.85,(960,440),(960,360),(960,390),'R',None,10),
 hit('monster',30,3,2,839.15,1.05,(950,430),(950,350),(960,400),'R',None,11),
 hit('godlike',33,4,3,853.50,2.2,(1040,420),(1450,340),(1390,360),'spin','GODLIKE',12,True),
 hit('legend',37,4,3,873.85,2.1,(1020,410),(1450,350),(1440,365),'L','LEGENDARY',13,True),
 plain('legend',41,1,875.95,876.75,(930,410),'zoom',1.15,text='WIPED OUT',kb=0),
 hit('legend2',42,3,2,892.05,1.2,(945,440),(905,350),(935,390),'L',None,14,True),
 plain('base',45,1,906.2,907.76,(930,400),'zoom',1.1,1.35),
 plain('base',46,2,0,0,(930,420),None,1.3,1.1,kb=0,big=True,keys=[(0,907.77),(1.0,908.00),(2,908.62)]),
 plain('base',48,.4,910.55,910.82,(960,430),None,1.16,1.14),
 plain('rank',48.4,1.6,911.0,911.45,(960,430),None,1.14,1.09),
 plain('rank',50,2,917.16,917.72,(343,400),'zoom',1.12,1.02,text='14 / 2 / 5',kb=.1,hz=1.4,hp=(620,325),tpv=(.5,.835),tph=(.74,.56)),
]
for i,s in enumerate(S): s['f']=PchipInterpolator(*zip(*s['keys'])); s['d']=s['f'].derivative(); s['sg']=1 if i%2 else -1; s['i']=i; s['next']=S[i+1]['tr'] if i+1<len(S) else None
NFR=round(TOTAL*B*FPS)
def seg(fi):
    b=fi/FPS/B; s=next(q for q in reversed(S) if b>=q['start']-1e-6); return b,s,min(b-s['start'],s['n']-1e-4)
def src(s,u):                                   # -> frame index, blend
    p=(float(s['f'](u))-OFF[s['clip']])*FPS; i=int(p+1e-6); a=p-i; sp=float(s['d'](u))/B
    if sp>.85: return (i if a<.5 else i+1),0.
    return (i,0.) if a<.08 else (i+1,0.) if a>.92 else (i,a)
def need():
    R={}
    for fi in range(NFR):
        b,s,u=seg(fi); i,a=src(s,u); brk=bool(s.get('brk') and (u-s['kb'])<-1e-6)
        for j in ((i,i+1) if a else (i,)): R.setdefault((s['clip'],brk),set()).add(j)
    return R
if __name__=='__main__':
    import collections
    R=need(); print({k:(len(v),min(v),max(v)) for k,v in R.items()},sum(map(len,R.values())),NFR)

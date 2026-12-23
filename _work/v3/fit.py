import numpy as np,glob
def rect(p,h): w=1+h*(p[:,1:2]-444); return (p-[960,444])/w
def mode(d,r=.35):                       # 2-dof robust translation
    s=d[::max(1,len(d)//90)]; k=(np.abs(d[None]-s[:,None]).max(2)<r).sum(1); c=s[k.argmax()]
    for _ in range(3): q=d[np.abs(d-c).max(1)<r]; c=q.mean(0)
    return c,len(q)
if __name__=='__main__':
    A=[]
    for f in glob.glob('*_trk.npy'):
        P=np.load(f,allow_pickle=True); A+= [q for q in P[::6] if len(q)>150 and 3<np.hypot(*np.median(q[:,2:]-q[:,:2],0))<25]
    print(len(A))
    for h in np.arange(0,.0011,.0001):
        s=[mode(rect(q[:,2:],h)-rect(q[:,:2],h),.12)[1]/len(q) for q in A]; print(f'{h:.4f} {np.mean(s):.4f}')

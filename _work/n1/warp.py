# time map of the fight: edit time T -> scene time. Slow motion is shorter, the last leap gets the time instead.
import numpy as np
X=[0,2,5.60,5.85,7.05,7.55,8.25,9.00,10.05,10.46,10.84,11.0]; Y=[0,2,5.60,5.88,7.95,8.50,8.93,9.46,10.15,10.42,10.84,11.0]
X=np.array(X,float);Y=np.array(Y,float);h=np.diff(X);d=np.diff(Y)/h;m=np.zeros(len(X)); m[0]=d[0];m[-1]=d[-1]
for i in range(1,len(X)-1): m[i]=3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
def w(x):
    x=min(max(x,X[0]),X[-1]); i=min(len(h)-1,int(np.searchsorted(X,x,'right')-1)); t=(x-X[i])/h[i]; a=h[i]
    return float((2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*a*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*a*m[i+1])
def inv(y):
    a,b=0.,11.
    for _ in range(40):
        c=(a+b)/2
        if w(c)<y: a=c
        else: b=c
    return (a+b)/2
if __name__=='__main__':
    for s in (5.07,5.53,6.38,7.53,8.10,8.5,9.46,10.24,10.8): print(s,'->',round(inv(s),3))
    v=[(w(k/60+.01)-w(k/60))/.01 for k in range(0,651)]; print('speed',min(v),max(v))

# 2x versions of only the frames/areas v5 uses: 60% AI (clean edges) + 40% plain resize (keeps the real texture)
import openvino as ov,numpy as np,cv2,os,sys
from plan5 import *
from r5 import UX,UY,UW,UH,CL
K,NK=int(sys.argv[1]),int(sys.argv[2]); c=ov.Core(); M={}
def ai(f):
    x=np.ascontiguousarray(f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255); k=x.shape
    if k not in M: M[k]=c.compile_model('../models/anime.onnx','CPU',{'PERFORMANCE_HINT':'LATENCY','INFERENCE_NUM_THREADS':4//NK})
    return (M[k](x)[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255).round().astype('uint8')
need={}
for f in range(NFR):
    g,s=seg(f); t=src(s,g); i=int(np.floor(t)); u=t-i; W=camera(s,g)[2]
    full=s['clip'] in('base','rank') or (s['clip']=='first' and W>905)
    for q in ([i] if u<.08 else [i+1] if u>.92 else [i,i+1]): need[(s['clip'],q)]=need.get((s['clip'],q),False) or full
todo=sorted(need)[K::NK]; print(len(need),sum(need.values()),flush=True); vc={}; n=0
if len(sys.argv)>3: sys.exit()
for n_,i in todo:
    o=f'up/{n_}_{i:04d}.jpg'
    if os.path.exists(o): continue
    v=vc.setdefault(n_,cv2.VideoCapture(CL+n_+'.mp4')); v.set(1,i); ok,f=v.read(); assert ok,(n_,i)
    if need[(n_,i)]: a=ai(f[0:452]); b=ai(f[436:888]); r=np.concatenate([a[:888],b[16:]])
    else: f=f[UY:UY+UH,UX:UX+UW]; r=ai(f)
    r=cv2.addWeighted(r,.6,cv2.resize(f,(f.shape[1]*2,f.shape[0]*2),interpolation=cv2.INTER_LANCZOS4),.4,0)
    cv2.imwrite(o+'.tmp.jpg',r,[1,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(o+'.tmp.jpg',o); n+=1
    if n%50==0: print(K,n,len(todo),flush=True)
print('done',K,n)

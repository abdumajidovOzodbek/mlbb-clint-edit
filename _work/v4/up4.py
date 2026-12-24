import openvino as ov,numpy as np,cv2,os,time,sys
from plan4 import need
CL='/home/user/mlbb-clint-edit/_work/clips/'; c=ov.Core(); M={}; T=int(sys.argv[1])
def ai(f):
    x=np.ascontiguousarray(f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255); k=x.shape
    if k not in M: M[k]=c.compile_model('../models/anime.onnx','CPU',{'PERFORMANCE_HINT':'LATENCY','INFERENCE_NUM_THREADS':T})
    return (M[k](x)[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255).round().astype('uint8')
want=[(n,i) for n,v in need().items() for i in sorted(v)]; t0=time.time(); k=0; miss=[]
for n,i in want:
    o=f'up2/{n}_{i:04d}.jpg'
    if os.path.exists(o): continue
    if n in('base','rank'): v=cv2.VideoCapture(CL+n+'.mp4'); v.set(1,i); f=v.read()[1]
    else: f=cv2.imread(f'cl3/{n}_{i:04d}.png')
    if f is None: miss.append((n,i)); continue
    a=ai(f[0:452]); b=ai(f[436:888]); r=np.concatenate([a[:888],b[16:]]); cv2.imwrite(o+'.tmp.jpg',r,[1,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(o+'.tmp.jpg',o); k+=1
    if k%20==0: print(k,round((time.time()-t0)/k,2),flush=True)
print('up4done',k,'missing',miss[:5],len(miss))

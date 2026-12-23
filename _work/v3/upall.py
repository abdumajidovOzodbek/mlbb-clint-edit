import openvino as ov,numpy as np,cv2,glob,os,time,sys
from plan import need
want=set(open('sharp_v.txt').read().split())|set(open('sharp_h.txt').read().split()); os.makedirs('up',exist_ok=True)
th=int(sys.argv[1]); m=None
c=ov.Core(); m=c.compile_model('../models/anime.onnx','CPU',{'PERFORMANCE_HINT':'LATENCY','INFERENCE_NUM_THREADS':th})
t0=time.time(); k=0
while True:
    todo=[w for w in sorted(want) if not os.path.exists(f'up/{w}.jpg')]
    if not todo: break
    av=[w for w in todo if os.path.exists(f'cl/{w}.png')]
    if not av: time.sleep(3); continue
    for w in av[:20]:
        f=cv2.imread(f'cl/{w}.png'); x=np.ascontiguousarray(f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255); H=f.shape[0]
        o=[]
        for a,b,p,q in((0,452,0,444),(436,888,8,452)):   # two strips keep memory low
            y=m(x[:,:,a:b])[0][0]; o.append(y[:,p*2:q*2])
        y=(np.concatenate(o,1).transpose(1,2,0)[...,::-1].clip(0,1)*255).round().astype('uint8')
        cv2.imwrite(f'up/tmp_{w}.jpg',y,[1,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(f'up/tmp_{w}.jpg',f'up/{w}.jpg'); k+=1
    print(k,len(todo),round((time.time()-t0)/k,2),'s/frame',flush=True)

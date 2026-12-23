# rebuild up2/ from the finished AI frames: only re-run the AI on regions the new cleaner changed
import openvino as ov,numpy as np,cv2,os,time,sys
want=sorted(set(open('sharp_v.txt').read().split())|set(open('sharp_h.txt').read().split())); os.makedirs('up2',exist_ok=True); c=ov.Core(); M={}
def ai(f):
    x=np.ascontiguousarray(f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255); k=x.shape
    if k not in M: m=c.read_model('../models/anime.onnx'); M[k]=c.compile_model('../models/anime.onnx','CPU',{'PERFORMANCE_HINT':'LATENCY','INFERENCE_NUM_THREADS':int(sys.argv[1])})
    return (M[k](x)[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255).round().astype('uint8')
T=((728,24,1192,272),(1320,352,1864,888),(696,664,1280,888),(1360,0,1864,352))
t0=time.time(); k=0
while 1:
    todo=[w for w in want if not os.path.exists(f'up2/{w}.jpg')]
    if not todo: break
    av=[w for w in todo if os.path.exists(f'cl3/{w}.png')]
    if not av: time.sleep(2); continue
    for w in av[:20]:
        f=cv2.imread(f'cl3/{w}.png')
        o=cv2.imread(f'cl/{w}.png') if os.path.exists(f'up/{w}.jpg') and not w.startswith('base') else None
        if o is None: a=ai(f[0:452]); b=ai(f[436:888]); r=np.concatenate([a[:888],b[16:]])
        else:
            r=cv2.imread(f'up/{w}.jpg'); d=(cv2.absdiff(f,o).max(2)>2).astype(np.uint8)
            if d.any():
                e=cv2.dilate(d,np.ones((9,9),np.uint8)); n=cv2.resize(f,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); P=8
                for x0,y0,x1,y1 in T:
                    if e[y0:y1,x0:x1].mean()>.004:
                        q=ai(f[y0:y1,x0:x1]); l,t,rr,bb=(0 if v in(0,888,1920) else P*2 for v in(x0,y0,x1,y1)); h,wd=q.shape[:2]; n[2*y0+t:2*y1-bb,2*x0+l:2*x1-rr]=q[t:h-bb,l:wd-rr]
                a=cv2.GaussianBlur(cv2.resize(e*255,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),(0,0),2.5); a=cv2.merge([a]*3); r=cv2.add(cv2.multiply(r,cv2.bitwise_not(a),scale=1/255),cv2.multiply(n,a,scale=1/255))
        cv2.imwrite(f'up2/tmp_{w}.jpg',r,[1,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(f'up2/tmp_{w}.jpg',f'up2/{w}.jpg'); k+=1
    print(k,len(todo),round((time.time()-t0)/k,2),flush=True)
print('up2done')

import bpy,sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from warp import w as W_
i,n,mode,w,h=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
def gpu():
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA'):
        try: p.compute_device_type=t; p.refresh_devices()
        except Exception as e: print(t,e); continue
        D=[d for d in p.devices if d.type==t]
        if D:
            for d in p.devices: d.use=d.type==t
            print('GPU',t,[d.name for d in D],flush=True); return True
    return False
for a in sys.argv[6:]:
    sc,last=a.split(':'); F=[f for k,f in enumerate(range(int(last))) if k%n==i and not os.path.exists(f'fx/{sc}/{f:05d}.png')]
    if not F: continue
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f'scene/{sc}.blend')); s=bpy.context.scene
    if mode=='gpu':
        if not gpu(): print('no graphics card found'); sys.exit(3)
        s.cycles.device='GPU'
    else: s.cycles.device='CPU'
    s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=int(os.environ.get('SPP') or (4 if sc=='fight' else 16 if mode=='gpu' else 6)); s.cycles.use_denoising=True; s.cycles.denoising_prefilter='FAST' if sc=='fight' else 'ACCURATE'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=20; os.makedirs(f'fx/{sc}',exist_ok=True)
    for f in F:
        p=os.path.abspath(f'fx/{sc}/{f:05d}.png')
        if os.path.exists(p): continue
        fi=sc=='fight'; u=W_(f/60)*60+1e-4 if fi else f; k=int(u//1); s.frame_set(k,subframe=round(u-k,3) if u-k>.002 else 0.0)
        s.render.motion_blur_shutter=.6*((W_(f/60+.005)-W_(f/60-.005))/.01 if fi and f>1 else 1); s.render.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print('F',sc,f,round(time.time()-t,1),flush=True)

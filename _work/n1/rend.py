# rend.py blend outdir f0 f1 step w h spp den
import bpy,sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from warp import w as W_
b,out,f0,f1,st,w,h,spp,den=sys.argv[1:10]
bpy.ops.wm.open_mainfile(filepath=b); s=bpy.context.scene
s.render.resolution_x=int(w); s.render.resolution_y=int(h); s.cycles.samples=int(spp); s.cycles.use_denoising=den=='1'
if len(sys.argv)>10: s.render.threads_mode='FIXED'; s.render.threads=int(sys.argv[10])
exr=int(w)>=1600
s.render.image_settings.file_format='PNG' if exr else 'JPEG'
if exr: s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=20
else: s.render.image_settings.quality=92
os.makedirs(out,exist_ok=True)
for f in range(int(f0),int(f1),int(st)):
    p=f'{out}/{f:05d}.'+('png' if exr else 'jpg')
    if os.path.exists(p): continue
    t=time.time(); u=W_(f/60)*60+1e-4 if 'fight' in b else f; n=int(u//1); s.frame_set(n,subframe=round(u-n,3) if u-n>.002 else 0.0); s.render.filepath=p; s.render.motion_blur_shutter=.6*((W_(f/60+.005)-W_(f/60-.005))/.01 if 'fight' in b and f>1 else 1); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t,1),flush=True)

import bpy,sys,os
b,f,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath=b); s=bpy.context.scene; c=s.cycles; print('T now',c.denoiser,c.denoising_input_passes,c.denoising_prefilter,c.denoising_quality,c.use_adaptive_sampling,c.adaptive_threshold,c.adaptive_min_samples,c.pixel_filter_type)
s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='PNG'; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=.24,.60,.45,.95; s.render.threads_mode='FIXED'; s.render.threads=2
import time
for n,sp,p,q,ad in [x.split(',') for x in sys.argv[5:]]:
    c.samples=int(sp); c.denoising_input_passes=p; c.denoising_prefilter=q; c.use_adaptive_sampling=ad=='1'; s.frame_set(f); s.render.filepath=os.path.abspath(f'qn/{n}.png'); t=time.time(); bpy.ops.render.render(write_still=True); print('T',n,round(time.time()-t,1))

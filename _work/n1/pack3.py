import bpy,sys,os,hashlib
b,o=sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=b); d=os.path.dirname(os.path.abspath(o)); os.makedirs(d+'/tex',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o)); n=0   # so that // points at the new folder
for i in bpy.data.images:
    if not i.packed_file: continue
    D=bytes(i.packed_file.data); e=os.path.splitext(i.filepath.split('\\')[-1].split('/')[-1])[1].lower() or {b'\x89PNG':'.png',b'\xff\xd8\xff\xe0':'.jpg'}.get(D[:4],'.png'); f=hashlib.sha1(D).hexdigest()[:16]+e; cs=i.colorspace_settings.name; al=i.alpha_mode
    if not os.path.exists(d+'/tex/'+f): open(d+'/tex/'+f,'wb').write(D)
    i.unpack(method='REMOVE'); i.filepath='//tex/'+f; i.colorspace_settings.name=cs; i.alpha_mode=al; n+=1
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o),compress=True); print('images',n,'SIZE',round(os.path.getsize(o)/1e6,1),'missing',sum(not os.path.exists(bpy.path.abspath(i.filepath)) for i in bpy.data.images if i.source=='FILE'))

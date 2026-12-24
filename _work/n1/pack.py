# self-contained copy of a blend: images and fonts inside, compressed
import bpy,sys,os
b,o=sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=b)
miss=[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
print('missing images',miss[:5],len(miss)); print('libs',[l.filepath for l in bpy.data.libraries]); bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all(); print('unpacked',[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file][:5]); bpy.ops.wm.save_as_mainfile(filepath=o,compress=True,copy=True); print('SIZE',round(os.path.getsize(o)/1e6,1))

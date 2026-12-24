import bpy,sys,os
b,o=sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=b); used=set()
for col in(bpy.data.objects,bpy.data.materials,bpy.data.node_groups,bpy.data.cameras,bpy.data.lights,bpy.data.worlds,bpy.data.shape_keys,bpy.data.meshes,bpy.data.curves,bpy.data.armatures,bpy.data.scenes):
    for x in col:
        for y in(x,getattr(x,'node_tree',None)):
            ad=getattr(y,'animation_data',None) if y else None
            if ad:
                if ad.action: used.add(ad.action.name)
                for t in ad.nla_tracks:
                    for s in t.strips:
                        if s.action: used.add(s.action.name)
A=[a for a in bpy.data.actions if a.name not in used]; print('actions',len(bpy.data.actions),'unused',len(A)); [bpy.data.actions.remove(a) for a in A]
bpy.data.orphans_purge(do_recursive=True); print('img',sorted([(round(i.packed_file.size/1e6,1),i.name) for i in bpy.data.images if i.packed_file])[-4:],round(sum(i.packed_file.size for i in bpy.data.images if i.packed_file)/1e6))
bpy.ops.wm.save_as_mainfile(filepath=o,compress=True,copy=True); print('SIZE',round(os.path.getsize(o)/1e6,1))

import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='mdl/gord/source/hero_Gord.fbx')
for i in bpy.data.images:
    n=i.name.split('.png')[0]
    i.filepath=bpy.path.abspath(f'/tmp/claude-0/s/865274369941/scratchpad/n1/mdl/gord/textures/{n}.png'); i.reload()
for a in bpy.data.actions: a.name=a.name.split('|')[1] if '|' in a.name else a.name; a.use_fake_user=True
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/865274369941/scratchpad/n1/bl/gord.blend')

import bpy,sys
from collections import Counter
for n in ('martis','sun','lapu'):
    bpy.ops.wm.open_mainfile(filepath=f'bl/{n}.blend')
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    if arm.animation_data:
        for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    for m in bpy.data.objects:
        if m.type!='MESH' or m.name.startswith('Ico'): continue
        C=Counter(); 
        for v in m.data.vertices:
            for g in v.groups:
                if g.weight>.3: C[m.vertex_groups[g.group].name]+=1
        if len(C)<9 : print(n,m.name,C.most_common(8),[ (b,arm.data.bones[b].parent.name if arm.data.bones[b].parent else None) for b,_ in C.most_common(4)])
        for b in ('Bip001 Prop1','Bip001 Prop2'):
            if b in C: print('   ',m.name,b,C[b])
    hd=[b for b in ('Bip001 R Hand','Bip001 L Hand')]
    wb=[b.name for b in arm.data.bones if b.parent is None or 'Prop' in b.name or 'aepon' in b.name or b.name in('Dummy001','Bone034','Bone035','Bone036','Bone035b','Bone042','Bone043')]
    for a in ('city_idle','fight_idle','attack1','skill1','run','dead'):
        act=bpy.data.actions[a]; arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]
        bpy.context.scene.frame_set(5)
        P=arm.pose.bones
        print(n,a,{b:[round(x,2) for x in P[b].matrix.translation] for b in wb+hd if b in P})

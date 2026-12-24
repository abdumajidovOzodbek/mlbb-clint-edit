"""shots.py SHOT f0 f1 step outdir W H SPP   (60 fps, S = one 16th of the song)"""
from gun import *
import time,os
S=60/82.42/4*60; sh=sys.argv[1]; F0,F1,ST=map(int,sys.argv[2:5]); od=sys.argv[5]; W,HH,SP=map(int,sys.argv[6:9]); os.makedirs(od,exist_ok=True)
s=reset(); mats(); cl=lambda u:min(1.,max(0.,u)); sm=lambda u:(lambda v:v*v*(3-2*v))(cl(u)); o3=lambda u:1-(1-cl(u))**3; lerp=lambda a,b,u:a+(b-a)*u
rnd=random.Random(4); ns=[[rnd.uniform(-1,1) for _ in range(900)] for _ in range(6)]
def noise(c,t): i=int(t); a=t-i; a=a*a*(3-2*a); return ns[c][i%900]*(1-a)+ns[c][(i+1)%900]*a
def shake(f,hits,amp=1):                 # hits in 16ths
    e=sum(a*math.exp(-(f/S-h)*S/60/.07) for h,a in hits if f/S>=h-1e-6)*amp; return [e*noise(c,f*.42+c*31) for c in range(4)]
def blur(on=True,sh=.5): s.render.use_motion_blur=on; s.render.motion_blur_shutter=sh
def lerpv(a,b,u): return tuple(x+(y-x)*u for x,y in zip(a,b))
if sh=='A':                               # 0..12: six rounds go in on 0,2,4,6,8,11
    N=round(12*S); studio(1.5); cy=cylinder(); H=[0,2,4,6,8,11]; carts=[]
    for i in range(6): c=cartridge(f'c{i}'); c.parent=cy; carts.append(c)
    light((-4,3.5,3.5),(0,1,0),3,700,(1,.42,.13),1.2); light((4.5,2.5,1.5),(0,1,0),1.2,650,(.5,.16,1),4); light((0,5,-4.5),(0,.6,0),4,160,(1,.12,.08),1); light((.5,6,4),(0,1,0),3,420,(1,.8,.6),2); light((-1,2.4,5),(0,1,0),2.5,260,(1,.85,.7),.6); fl=light((.4,3.2,-1.8),(0,1,-.6),.8,1,(1,.6,.25),name='flash')
    cam=camera(50,2.4); blur()
    for f in range(-2,N+3):
        q=f/S; n=0; rot=0.
        for k in range(1,6):              # turn one chamber between two rounds
            a=H[k-1]+.35; b=H[k]-.75; rot+=pi/3*sm((q-a)/max(.5,b-a))
        rot+=2.2*pi*cl(q-11.12)**1.6 if q>11.12 else 0
        jolt=sum(.10*math.exp(-(q-h)*2.6)*math.sin((q-h)*7) for h in H if q>=h); key(cy,f,loc=(0,-.10*sum(math.exp(-(q-h)*3.0) for h in H if q>=h),0),rot=(0,-(rot)+jolt*.25+pi,0))
        for i,c in enumerate(carts):      # round i sits in chamber i; chamber i is at the bottom when it is loaded
            u=(q-(H[i]-1.05))/1.05; y=1.0 if u>=1 else 1.0+4.6*(1-cl(u)**2.2) if u>-.3 else 30; key(c,f,loc=(RC*math.sin(i*pi/3),y,RC*math.cos(i*pi/3)),rot=(0,(1-cl(u))*3,0))
        d=shake(f,[(h,1) for h in H]); 
        if q<3.0: p,t,r,fo=lerpv((1.75,5.2,.95),(1.45,4.7,.75),q/3),(.06,.95,-.05),.14,48
        elif q<7.0: u=(q-3)/4; p,t,r,fo=lerpv((-3.9,2.7,-.95),(-3.3,3.2,-1.25),u),(-.12,.85,-.22),-.13,52
        else: u=(q-7)/5; p,t,r,fo=lerpv((.35,3.7,-1.7),(.05,3.1,-1.35),u),(0,.95,-.38),.05+.2*u,42
        aim(cam,(p[0]+.05*d[0],p[1]-.12*abs(d[1]),p[2]+.05*d[2]),(t[0]+.05*d[1],t[1],t[2]+.06*d[0]),r+.05*d[3],focus=(Vector(p)-Vector((0,1.0,-.45))).length); cam.data.lens=fo
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cam.data.keyframe_insert('lens',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
        e=sum(math.exp(-(q-h)*2.4) for h in H if q>=h); fl.data.energy=2+520*e; fl.data.keyframe_insert('energy',frame=f)
elif sh=='B':                             # 12..20: gun swings onto the viewer, cocks on 16, fires on 19
    N=round(8*S); studio(1.35); G,ham=gun(); cy=cylinder(); cy.parent=G
    for i in range(6): c=cartridge(f'c{i}'); c.location=(RC*math.sin(i*pi/3),1.0,RC*math.cos(i*pi/3)); c.parent=cy
    light((-5,-7,5),(0,-2,0),3,1500,(1,.45,.15),1.5); light((6,-5,1),(0,-3,0),1.5,1300,(.5,.2,1),5); light((0,-9,-3),(0,-5,0),4,260,(1,.2,.1),1); light((1,-2,7),(0,-2,0),5,600,(1,.9,.8),.8); fl=light((.2,-7.2,.6),(0,-5,.6),1.2,1,(1,.5,.16),name='flash')
    cam=camera(40,1.7); blur()
    for f in range(-2,N+3):
        q=f/S; u=cl(q/1.7); tw=1-(1-u)**3; osw=math.sin(cl((q-1.0)/2.2)*pi)*.05 if q>1 else 0
        k=cl((q-3.45)/.55); rec=math.exp(-(q-7)*2.2) if q>=7 else 0
        key(G,f,loc=(0,.9*rec,.10*rec),rot=(.05*(1-tw)+.20*rec,0,1.35*(1-tw)-osw)); key(ham,f,rot=(.85*sm(k) if q<6.9 else .85*(1-cl((q-6.9)/.1)),0,0)); key(cy,f,rot=(0,-pi/3*sm(k)-pi*0,0))
        d=shake(f,[(0,1.2),(4,.8),(7,2.6)]); v=sm(q/7); p=lerpv((1.55,-9.6,.0),(.55,-8.1,.42),v); t=lerpv((.15,-3.6,.35),(.02,-5.2,.60),v)
        aim(cam,(p[0]+.06*d[0],p[1],p[2]+.06*d[1]),(t[0]+.08*d[2],t[1],t[2]+.08*d[3]),.10-.10*v+.05*d[0],focus=lerp(5.5,2.75,sm(q/2)) if q<2 else (Vector(p)-Vector((0,-5.5,RC))).length); cam.data.lens=lerp(34,44,v)
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cam.data.keyframe_insert('lens',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
        fl.data.energy=1+(9000*math.exp(-(q-7)*1.3) if q>=7 else 60*math.exp(-(q-4)*2) if q>=4 else 0); fl.data.keyframe_insert('energy',frame=f)
elif sh=='C':                             # 20..24: silence. The bullet hangs in the air, then jumps at the lens
    N=round(4*S); studio(1.7); B=D.objects.new('bul',None); C.scene.collection.objects.link(B)
    b=lathe([(0,1.0),(.30,1.0),(.345,.95),(.36,.88),(.36,.46),(.335,.44),(.335,.38),(.36,.36),(.36,.20),(.335,.18),(.335,.12),(.36,.10),(.358,-.10),(.342,-.32),(.305,-.56),(.25,-.78),(.18,-.95),(.10,-1.07),(.04,-1.115),(0,-1.12)],M.copper,'bullet',128)
    T=[]
    for k in range(6):                    # rifling marks: shallow slanted grooves
        a=k*pi/3; g=box(.075,.92,.05,(.368*math.sin(a),.46,.368*math.cos(a)),None,0); g.rotation_euler=(0,a,0); bpy.context.view_layer.update(); g.matrix_world=Matrix.Translation(g.location)@Matrix.Rotation(a,4,'Y')@Matrix.Rotation(.22,4,'Z'); T.append(g)
    for g in T: bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); C.view_layer.objects.active=g; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); cut(b,[g])
    smooth(b,30); b.parent=B
    gl=mat('glassy',(1,1,1),.0,0); pb=gl.node_tree.nodes['Principled BSDF']; pb.inputs['Transmission Weight'].default_value=1; pb.inputs['IOR'].default_value=1.045; pb.inputs['Specular IOR Level'].default_value=.12
    for i,(y,r,w) in enumerate(((-.95,.50,.02),(-.2,.86,.028),(.9,1.35,.04),(2.3,2.0,.055),(4.2,2.9,.08))): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,location=(0,y,0),rotation=(pi/2,0,0),major_segments=160,minor_segments=24); t=C.object; t.scale=(1,1,.35); t.data.materials.append(gl); smooth(t,80); t.parent=B
    r2=random.Random(5)
    for i in range(130):                  # burning powder hanging behind it
        a=r2.uniform(0,2*pi); rr=.25+r2.random()**.7*3.2; bpy.ops.mesh.primitive_ico_sphere_add(radius=r2.uniform(.012,.05),subdivisions=2,location=(rr*math.sin(a),r2.uniform(1.4,13),rr*math.cos(a))); C.object.data.materials.append(M.ember)
    fire=mat('fire',(0,0,0),1,0,(1,.13,.012),1.7)
    for i in range(26): a=r2.uniform(0,2*pi); rr=r2.random()*1.7; bpy.ops.mesh.primitive_ico_sphere_add(radius=r2.uniform(.25,.7),subdivisions=3,location=(rr*math.sin(a),17+r2.uniform(-2,2),rr*math.cos(a))); C.object.data.materials.append(fire)
    light((-4,-2,3),(0,0,0),3,650,(1,.5,.18),1); light((4,1.5,-1.2),(0,0,0),1,520,(.5,.2,1),4); light((3,-4,3.5),(0,0,0),2,420,(1,.72,.45),2); light((0,-5,-2.5),(0,0,0),3,140,(1,.75,.6),.8); light((0,3,4),(0,0,0),3,420,(1,.35,.1),1)
    cam=camera(62,1.5); blur(True,.5)
    for f in range(-2,N+3):
        q=f/S; go=cl((q-3.45)/.55)**2.6; key(B,f,loc=(0,-.22*q-3.0*go,0),rot=(0,-.55*q-3*go,0))
        p=lerpv((3.35,-2.75,.75),(2.35,-3.45,.45),sm(q/4)); p=lerpv(p,(0,-4.0,0),go); aim(cam,p,lerpv((.05,-.02,.0),(0,-.45,0),sm(q/4)),.16-.12*q/4,focus=max(.5,(Vector(p)-Vector((0,-.9-.22*q-3.0*go,0))).length))
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
elif sh=='D':                             # end title
    N=int(sys.argv[9]) if len(sys.argv)>9 else 181; studio(1.2); fo='/tmp/claude-0/s/865274369941/scratchpad/v4/Anton-Regular.ttf'
    fm=mat('floor',(.012,.010,.016),.12,0,coat=1,bump=.10,scale=7); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,0)); C.object.data.materials.append(fm); fl_=C.object
    t1=text('CLINT',3.9,fo,.5,.06,M.goldp,M.dark,1.06); t1.rotation_euler=(pi/2,0,0); t2=text('14 KILLS',1.0,fo,.12,.016,mat('ktx',(.6,.02,.01),.3,0,(1,.035,.004),.75),M.dark,1.12); t2.rotation_euler=(pi/2,0,0)
    # rigid bodies: spent cases rain down
    bpy.ops.rigidbody.world_add(); s.rigidbody_world.point_cache.frame_start=-40; s.rigidbody_world.point_cache.frame_end=N+5; s.rigidbody_world.time_scale=1; s.rigidbody_world.substeps_per_frame=8; s.frame_start=-40; s.frame_end=N+5
    def rb(o,ty,shp,rest=.45):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o; bpy.ops.rigidbody.object_add(type=ty); o.rigid_body.collision_shape=shp; o.rigid_body.restitution=rest; o.rigid_body.friction=.4
    rb(fl_,'PASSIVE','BOX',.5); src=lathe([(0,.0),(.10,0),(.115,-.012),(.13,0),(.27,0),(.288,-.02),(.288,-.065),(.242,-.085),(.242,-.12),(.249,-.15),(.249,-1.16),(.24,-1.2),(.225,-1.2),(.225,-.2),(0,-.2)],M.brass,'case',48); r2=random.Random(11)
    for i in range(64):
        o=src if i==0 else src.copy(); 
        if i: C.scene.collection.objects.link(o)
        side=1 if i%2 else -1; front=r2.random()<.62; o.location=(side*(r2.uniform(3.0,7.5) if front else r2.uniform(.3,8.5)),r2.uniform(-4.4,-.9) if front else r2.uniform(1.4,5),r2.uniform(2.2,13)); o.rotation_euler=[r2.uniform(0,6.28) for _ in range(3)]; o.scale=(.62,)*3; rb(o,'ACTIVE','CYLINDER' if 0 else 'CONVEX_HULL')
    with C.temp_override(scene=s,point_cache=s.rigidbody_world.point_cache): bpy.ops.ptcache.bake(bake=True)
    light((-7,-6,7),(0,0,1.5),4,2100,(1,.5,.2),2); light((8,-3,3),(0,0,1.5),2,1900,(.5,.18,1),7); light((0,-9,5),(0,0,1.5),6,800,(1,.85,.7),1.2); light((0,6,5),(0,0,1.5),9,1500,(1,.2,.08),2); fx=light((0,-5,3),(0,0,1.5),3,1,(1,.8,.55),name='flash')
    cam=camera(38,3.2); blur()
    for f in range(-2,N+3):
        q=f/S; a=cl(q/1.0); z=2.25+7*(1-a)**3 if q<1 else 2.25; key(t1,f,loc=(0,-6.5*(1-a)**2.5,z-.15),rot=(pi/2-.9*(1-a)**2,0,0),sc=1); b=cl((q-4.2)/.8); key(t2,f,loc=(0,-1.25-7*(1-b)**2.5,.52+3*(1-b)**2),rot=(pi/2-1.2*(1-b)**2,0,0),sc=1 if q>3.6 else .001)
        d=shake(f,[(1,2.6),(5,1.7)]); v=f/N; ang=-.24+.36*sm(v); R=lerp(11.0,8.7,o3(v)); p=(R*math.sin(ang),-R*math.cos(ang),lerp(1.0,1.75,sm(v))); aim(cam,(p[0]+.07*d[0],p[1],p[2]+.07*d[1]),(.05*d[2],0,1.72+.06*d[3]),.03*d[0]+.03-.03*v,focus=R-.3)
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
        fx.data.energy=1+(5200*math.exp(-(q-1)*1.6) if q>=1 else 0)+(2400*math.exp(-(q-5)*1.6) if q>=5 else 0); fx.data.keyframe_insert('energy',frame=f)
elif sh=='N':                             # gold kill numbers, transparent background; frame = number*12 + step
    studio(1.3); s.render.film_transparent=True; s.render.use_motion_blur=False; fo='/tmp/claude-0/s/865274369941/scratchpad/v4/Anton-Regular.ttf'; N=15*12
    red=mat('redside',(.5,.02,.01),.3,1,(1,.05,.005),.5); T={}
    for n in range(1,15): t=text(f'{n:02d}',2.6,fo,.34,.05,M.goldp,red,1.05); t.data.transform(Matrix.Shear('XY',4,(.17,0)) if 0 else Matrix(((1,.17,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)))); T[n]=t
    light((-4,3.5,6),(0,0,0),2.5,620,(1,.62,.30),1.2); light((5,.5,3),(0,0,0),1.2,520,(.55,.25,1),5); light((0,5,3.5),(0,0,0),5,420,(1,.9,.8),.8); light((0,-5,3),(0,0,0),5,180,(1,.3,.12),1)
    M.goldp.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.36; M.goldp.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.42,.08,1); M.goldp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.16; light((0,2.2,9.5),(0,.3,0),7,430,(1,.88,.70),1.6)
    cam=camera(80,16); cam.data.dof.use_dof=False; aim(cam,(0,-1.1,8.2),(0,0,0))
    for n,t in T.items():
        for q in (0,n*12,n*12+12): t.hide_render=not(q==n*12); t.keyframe_insert('hide_render',frame=q)
        for j in range(12): e=(1-j/11)**2.4; key(t,n*12+j,rot=(.75*e,-1.0*e*(1 if n%2 else -1),.22*e*(1 if n%2 else -1)))
linear(); print('frames',N,flush=True)
for f in range(F0,min(F1,N),ST):
    p=f'{od}/{sh}_{f:04d}.png' if sh!='N' else f'{od}/N{f//12:02d}_{f%12:02d}.png'
    if os.path.exists(p): continue
    t=time.time(); s.frame_set(f); out(s,p[:-4]+'_tmp.png',W,HH,SP); bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'_tmp.png',p); print(sh,f,round(time.time()-t,1),flush=True)

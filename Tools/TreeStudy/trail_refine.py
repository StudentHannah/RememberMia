import unreal as u, math as m,os,json
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
B='/Game/RememberMia'
R=B+'/TreeStudy'
V=u.Vector
assert L.load_level(B+'/Maps/L_RememberMia_Wald')
aa=A.get_all_level_actors()
cls=E.load_asset(B+'/Blueprints/BP_ScatterCluster').generated_class()
get=lambda folder: next(o for p in E.list_assets(R+'/'+folder+'/geometric',True,False) if isinstance(o:=E.load_asset(p),u.StaticMesh))
bet=get('european_beech')
bir=get('silver_birch')
pts=[(-2800,-120),(-2180,-520),(-1500,-890),(-750,-670),(-70,-50),(520,580),(1200,650),(1780,120),(2240,0)]
def dist(p):
    def seg(a,b):
        x,y=a;dx=b[0]-x;dy=b[1]-y
        t=max(0,min(1,((p.x-x)*dx+(p.y-y)*dy)/(dx*dx+dy*dy)))
        return m.hypot(p.x-x-t*dx,p.y-y-t*dy)
    return min(seg(a,b) for a,b in zip(pts,pts[1:]))
out=[[],[]]
for a in aa:
    if str(a.get_folder_path())!='09 Tree Canopy/Main woodland':continue
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    sm=c.get_editor_property('static_mesh')
    if not any(w in sm.get_name() for w in ('spruce','pine')):continue
    rm=[]
    for i in range(c.get_instance_count()):
        t=c.get_instance_transform(i,True)
        if isinstance(t,tuple):t=t[-1]
        p=t.translation
        if dist(p)>=485:continue
        incoming=bet if i%3 else bir; box=incoming.get_bounding_box()
        sc=t.scale3d
        old=sm.get_bounding_box()
        h=(old.get_editor_property('max').z-old.get_editor_property('min').z)*sc.z
        new=(box.get_editor_property('max').z-box.get_editor_property('min').z)
        ns=h/new*.94
        original_floor=p.z+old.get_editor_property('min').z*sc.z
        t.translation=V(p.x,p.y,original_floor-box.get_editor_property('min').z*ns)
        t.scale3d=V(ns,ns,ns)
        out[0 if incoming==bet else 1].append(t)
        rm.append(i)
    for i in reversed(rm):assert c.remove_instance(i)
for sm,ls in zip((bet,bir),out):
    a=A.spawn_actor_from_class(cls,V(0,0,0))
    a.set_actor_label('Broadleaf trail verge '+sm.get_name());a.set_folder_path('09 Tree Canopy/Trail edge')
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(sm);c.set_collision_profile_name('NoCollision');c.set_cull_distances(11200,15900)
    c.add_instances(ls,False,True,False)
# Soft neutral fill, limited to the woodland; the primary golden sunlight remains untouched.
for x,y in ((-1760,-790),(-500,-600),(920,520),(1770,255)):
    a=A.spawn_actor_from_class(u.PointLight,V(x,y,1120))
    a.set_actor_label('Soft shadow fill');a.set_folder_path('09 Tree Canopy/Evening fill')
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_editor_property('attenuation_radius',1720.0)
    c.set_editor_property('intensity',9500.0)
    c.set_editor_property('light_color',u.Color(228,238,251,255))
    c.set_editor_property('cast_shadows',False)
    c.set_editor_property('volumetric_scattering_intensity',0.0)
assert L.save_current_level()
u.log('TREES_TRAIL_SAVED '+str(sum(map(len,out))))


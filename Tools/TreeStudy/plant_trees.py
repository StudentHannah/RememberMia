"""Replace only tree visuals, retaining the route and borrowed trunk collision."""
import unreal as u, os, random, math as m, json
from collections import defaultdict, Counter
P=os.path.dirname(__file__)
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
V=u.Vector
BASE='/Game/RememberMia'
MAP=BASE+'/Maps/L_RememberMia_Wald'
assert E.does_asset_exist(MAP)
assert L.load_level(MAP)
actors=A.get_all_level_actors()
assert len(actors)>370
assert not any(str(a.get_folder_path()).startswith('09 Tree Canopy') for a in actors)
models={k:E.load_asset(v) for k,v in json.load(open(os.path.join(P,'imported_trees.json'))).items()}
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
for k,v in models.items():
    assert v,k
    ns=S.get_nanite_settings(v)
    ns.set_editor_property('enabled',False)
    S.set_nanite_settings(v,ns,True)
    assert S.get_lod_count(v)==2
    assert E.save_loaded_asset(v,True),k
BP=E.load_asset(BASE+'/Blueprints/BP_ScatterCluster').generated_class()
def xfs(a,c):
    if isinstance(c,u.InstancedStaticMeshComponent):
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i,True)
            if isinstance(t,tuple):t=t[-1]
            if t:yield t
    else:yield a.get_actor_transform()
def scale(t):return t.scale3d
def base(t):
    return u.MathLibrary.transform_location(t,V(0,0,-50))
pine_near=[]
for a in actors:
    f=str(a.get_folder_path())
    if not f.endswith('/Canopy'):continue
    for c in a.get_components_by_class(u.StaticMeshComponent):
        s=c.get_editor_property('static_mesh')
        if s and s.get_name()=='SM_Leaves_pine':
            for t in xfs(a,c):
                p=t.translation
                pine_near.append((p.x,p.y))
assert len(pine_near)>250
rnd=random.Random(514062)
groups=defaultdict(list)
ab=Counter()
roots_seen=set()
def place(x,y,z,height,style,region):
    hashid=(round(x),round(y))
    if hashid in roots_seen:return
    roots_seen.add(hashid)
    sm=models[style]
    box=sm.get_bounding_box()
    bot=box.get_editor_property('min');top=box.get_editor_property('max')
    sf=height/max(100,top.z-bot.z)
    ratio=rnd.uniform(.92,1.14) if style in ('norway-spruce','scots-pine') else rnd.uniform(.95,1.21)
    trans=u.Transform(
        location=V(x,y,z-bot.z*sf-5),
        rotation=u.Rotator(yaw=rnd.uniform(0,360)),
        scale=V(sf*ratio,sf*ratio,sf))
    groups[(region,style)].append(trans)
    ab[style]+=1
for a in actors:
    f=str(a.get_folder_path())
    if not (f.startswith('03 Forest') or f.startswith('05 Clearing')):continue
    for c in a.get_components_by_class(u.StaticMeshComponent):
        sm=c.get_editor_property('static_mesh')
        if not sm:continue
        model=sm.get_name()
        mat=c.get_material(0)
        mm=mat.get_name() if mat else ''
        if f.endswith('/Trunks'):
            # The first trunk section is the only one with collision. Leave that component in the level, invisible.
            if str(c.get_collision_profile_name())=='BlockAll':
                for t in xfs(a,c):
                    p=base(t);sz=scale(t)
                    if abs(p.z)>45 or sz.z<.9:continue
                    zone='Clearing' if f.startswith('05') else 'Distant woodland' if '/Forest edge/' in f else 'Main woodland'
                    near=min(((p.x-x)**2+(p.y-y)**2 for (x,y) in pine_near),default=1e12)
                    if near<52**2:
                        species=rnd.choices(['norway-spruce','scots-pine'],[.76,.24])[0]
                    elif mm=='M_PaleBark' or zone=='Clearing' and rnd.random()<.30:
                        species='silver-birch'
                    else:
                        species=rnd.choices(['european-beech','silver-birch','scots-pine'],[.77,.16,.07])[0]
                    old=sz.z*100/.57
                    # A realistic mix of mature and smaller trees, with no change to the original bases.
                    extra=rnd.uniform(1.30,1.78)
                    if zone=='Clearing':extra*=.87
                    h=max(530,min(1770,old*extra))
                    place(p.x,p.y,p.z,h,species,zone)
            c.set_visibility(False,True)
        elif f.endswith('/Canopy'):
            c.set_visibility(False,True)
        elif f=='05 Clearing/Wooded ridge':
            if model=='Cylinder':
                for t in xfs(a,c):
                    p=base(t)
                    h=scale(t).z*100
                    k=rnd.choices(['european-beech','silver-birch','norway-spruce','scots-pine'],[5,2,2,1])[0]
                    place(p.x,p.y,p.z,h*rnd.uniform(1.27,1.67),k,'Clearing ridge')
                c.set_visibility(False,True)
            elif model=='SM_Leaves_broad':
                c.set_visibility(False,True)
assert len(roots_seen)>320,len(roots_seen)
for (zone,k),ls in groups.items():
    a=A.spawn_actor_from_class(BP,V(0,0,0))
    a.set_actor_label('%s (%d)'%(k.replace('-',' ').title(),len(ls)))
    a.set_folder_path('09 Tree Canopy/'+zone)
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(models[k]);c.set_collision_profile_name('NoCollision')
    c.set_cull_distances(11200,15900)
    c.add_instances(ls,False,True,False)
    # A denser canopy darkens the scene: compensate slightly while preserving the original evening sun.
for a in actors:
    if isinstance(a,u.SkyLight):
        a.get_component_by_class(u.SkyLightComponent).set_intensity(1.58)
ue=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ue.set_level_viewport_camera_info(V(-6810,-330,176),u.Rotator(pitch=-1,yaw=17))
assert L.save_current_level()
with open(os.path.join(P,'trees.json'),'w') as f:json.dump({'trees':len(roots_seen),'by_species':dict(ab),'instances':len(groups)},f,indent=2)
u.log('TREES_SAVED '+str(dict(ab)))


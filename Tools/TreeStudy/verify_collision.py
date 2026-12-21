import unreal as u,json,os,hashlib
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
BASE='/Game/RememberMia/Maps/'
def serialize(t):
    return [round(f,3) for p in (t.translation,t.rotation,t.scale3d) for f in ([p.x,p.y,p.z,p.w] if isinstance(p,u.Quat) else [p.x,p.y,p.z])]
def capture(map):
    assert L.load_level(BASE+map)
    markers=[]
    hits=[]
    for a in A.get_all_level_actors():
        if isinstance(a,u.PlayerStart):markers.append(serialize(a.get_actor_transform()))
        for c in a.get_components_by_class(u.StaticMeshComponent):
            fn=str(c.get_collision_profile_name())
            if fn in ('NoCollision','OverlapAll','OverlapAllDynamic') or str(c.get_collision_enabled()).find('NO_COLLISION')>=0:continue
            sm=c.get_editor_property('static_mesh')
            if not sm:continue
            ar=[str(a.get_folder_path()),sm.get_path_name(),fn,serialize(a.get_actor_transform())]
            if isinstance(c,u.InstancedStaticMeshComponent):
                inst=[]
                for i in range(c.get_instance_count()):
                    t=c.get_instance_transform(i,True)
                    if isinstance(t,tuple):t=t[-1]
                    inst.append(serialize(t))
                ar.append(inst)
            hits.append(json.dumps(ar))
    return sorted(hits),sorted(markers)
original,original_starts=capture('L_RememberMia_Natur')
revised,revised_starts=capture('L_RememberMia_Wald')
report={'level_loaded':True,'colliders':len(revised),'matching_collision_components_and_transforms': original==revised,'matching_player_start':original_starts==revised_starts,'digest':hashlib.sha256(''.join(revised).encode()).hexdigest()}
with open(os.path.join(os.path.dirname(__file__),'collision_compare.json'),'w') as f:json.dump(report,f,indent=2)
assert report['matching_collision_components_and_transforms'] and report['matching_player_start']
u.log('TREES_COLLISION_UNCHANGED '+str(report))

